import { ViewerError } from "../security";

export interface ParsedPointCloud {
  positions: Float32Array;
  colors?: Float32Array;
  vertexCount: number;
}

const TYPE_INFO: Record<string, { size: number; kind: "int" | "uint" | "float" }> = {
  char: { size: 1, kind: "int" },
  int8: { size: 1, kind: "int" },
  uchar: { size: 1, kind: "uint" },
  uint8: { size: 1, kind: "uint" },
  short: { size: 2, kind: "int" },
  int16: { size: 2, kind: "int" },
  ushort: { size: 2, kind: "uint" },
  uint16: { size: 2, kind: "uint" },
  int: { size: 4, kind: "int" },
  int32: { size: 4, kind: "int" },
  uint: { size: 4, kind: "uint" },
  uint32: { size: 4, kind: "uint" },
  float: { size: 4, kind: "float" },
  float32: { size: 4, kind: "float" },
  double: { size: 8, kind: "float" },
  float64: { size: 8, kind: "float" },
};

interface PlyProperty {
  name: string;
  type: string;
}

function findHeaderEnd(bytes: Uint8Array): { text: string; dataOffset: number } {
  const marker = new TextEncoder().encode("end_header");
  let markerStart = -1;
  for (let i = 0; i <= bytes.length - marker.length; i += 1) {
    let match = true;
    for (let j = 0; j < marker.length; j += 1) {
      if (bytes[i + j] !== marker[j]) {
        match = false;
        break;
      }
    }
    if (match) {
      markerStart = i;
      break;
    }
  }
  if (markerStart < 0) {
    throw new ViewerError("PLY_INVALID_HEADER", "end_header marker not found");
  }
  let offset = markerStart + marker.length;
  while (offset < bytes.length && (bytes[offset] === 13 || bytes[offset] === 10)) {
    offset += 1;
  }
  const text = new TextDecoder("ascii").decode(bytes.slice(0, markerStart));
  return { text, dataOffset: offset };
}

function readValue(view: DataView, offset: number, type: string): number {
  switch (type) {
    case "char":
    case "int8":
      return view.getInt8(offset);
    case "uchar":
    case "uint8":
      return view.getUint8(offset);
    case "short":
    case "int16":
      return view.getInt16(offset, true);
    case "ushort":
    case "uint16":
      return view.getUint16(offset, true);
    case "int":
    case "int32":
      return view.getInt32(offset, true);
    case "uint":
    case "uint32":
      return view.getUint32(offset, true);
    case "float":
    case "float32":
      return view.getFloat32(offset, true);
    case "double":
    case "float64":
      return view.getFloat64(offset, true);
    default:
      throw new ViewerError("PLY_UNSUPPORTED_PROPERTY", `unsupported PLY property type: ${type}`);
  }
}

export function parsePointCloudPly(buffer: ArrayBuffer): ParsedPointCloud {
  const bytes = new Uint8Array(buffer);
  if (bytes.length < 16) {
    throw new ViewerError("PLY_INVALID_HEADER", "file is too small to be a PLY");
  }
  const { text, dataOffset } = findHeaderEnd(bytes);
  const lines = text.split(/\r?\n/).map((line) => line.trim()).filter(Boolean);
  if (lines[0] !== "ply") {
    throw new ViewerError("PLY_INVALID_HEADER", "missing ply magic line");
  }
  let format = "";
  let vertexCount = -1;
  const properties: PlyProperty[] = [];
  let inVertexElement = false;
  let sawNonVertexElement = false;
  for (const line of lines.slice(1)) {
    const parts = line.split(/\s+/);
    if (parts[0] === "format") {
      format = parts[1];
    } else if (parts[0] === "element") {
      const elementName = parts[1];
      const count = Number(parts[2]);
      if (elementName === "vertex") {
        vertexCount = count;
        inVertexElement = true;
      } else {
        inVertexElement = false;
        if (count > 0) {
          sawNonVertexElement = true;
        }
      }
    } else if (parts[0] === "property" && inVertexElement) {
      if (parts[1] === "list") {
        throw new ViewerError("PLY_UNSUPPORTED_PROPERTY", "list properties on vertex element are not supported");
      }
      if (!TYPE_INFO[parts[1]]) {
        throw new ViewerError("PLY_UNSUPPORTED_PROPERTY", `unsupported PLY property type: ${parts[1]}`);
      }
      properties.push({ name: parts[2], type: parts[1] });
    }
  }
  if (format !== "binary_little_endian") {
    throw new ViewerError("PLY_UNSUPPORTED_FORMAT", `only binary_little_endian PLY is supported, got ${format || "unknown"}`);
  }
  if (vertexCount <= 0 || properties.length === 0) {
    throw new ViewerError("PLY_INVALID_HEADER", "missing vertex element or properties");
  }
  if (sawNonVertexElement) {
    throw new ViewerError("PLY_UNSUPPORTED_FORMAT", "PLY with additional non-vertex elements is not supported in v1");
  }

  const stride = properties.reduce((total, property) => total + TYPE_INFO[property.type].size, 0);
  const expectedBytes = dataOffset + vertexCount * stride;
  if (bytes.length < expectedBytes) {
    throw new ViewerError("PLY_TRUNCATED", `expected at least ${expectedBytes} bytes, got ${bytes.length}`);
  }
  const indexByName = new Map(properties.map((property, index) => [property.name, index]));
  for (const required of ["x", "y", "z"]) {
    if (!indexByName.has(required)) {
      throw new ViewerError("PLY_INVALID_HEADER", `missing vertex property: ${required}`);
    }
  }
  const hasColor = ["red", "green", "blue"].every((name) => indexByName.has(name));
  const positions = new Float32Array(vertexCount * 3);
  const colors = hasColor ? new Float32Array(vertexCount * 3) : undefined;
  const view = new DataView(buffer);

  for (let vertex = 0; vertex < vertexCount; vertex += 1) {
    let offset = dataOffset + vertex * stride;
    const values: number[] = [];
    for (const property of properties) {
      values.push(readValue(view, offset, property.type));
      offset += TYPE_INFO[property.type].size;
    }
    positions[vertex * 3] = values[indexByName.get("x")!];
    positions[vertex * 3 + 1] = values[indexByName.get("y")!];
    positions[vertex * 3 + 2] = values[indexByName.get("z")!];
    if (colors) {
      for (let channel = 0; channel < 3; channel += 1) {
        const propertyName = ["red", "green", "blue"][channel];
        const propertyIndex = indexByName.get(propertyName)!;
        const propertyType = properties[propertyIndex].type;
        const raw = values[propertyIndex];
        colors[vertex * 3 + channel] =
          TYPE_INFO[propertyType].kind === "uint" && TYPE_INFO[propertyType].size === 1 ? raw / 255 : raw > 1 ? raw / 255 : raw;
      }
    }
  }
  return { positions, colors, vertexCount };
}
