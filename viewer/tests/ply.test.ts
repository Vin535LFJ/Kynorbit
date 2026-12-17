import { describe, expect, it } from "vitest";
import { parsePointCloudPly } from "../src/loaders/ply";
import { ViewerError } from "../src/security";

function buildBinaryPly(): ArrayBuffer {
  const header = [
    "ply",
    "format binary_little_endian 1.0",
    "element vertex 2",
    "property float x",
    "property float y",
    "property float z",
    "property uchar red",
    "property uchar green",
    "property uchar blue",
    "end_header",
    "",
  ].join("\n");
  const headerBytes = new TextEncoder().encode(header);
  const stride = 12 + 3;
  const buffer = new ArrayBuffer(headerBytes.length + stride * 2);
  new Uint8Array(buffer).set(headerBytes, 0);
  const view = new DataView(buffer);
  let offset = headerBytes.length;
  const vertices = [
    [1.0, 2.0, 3.0, 255, 0, 0],
    [-1.5, 0.25, 4.5, 0, 128, 255],
  ];
  for (const vertex of vertices) {
    view.setFloat32(offset, vertex[0], true);
    view.setFloat32(offset + 4, vertex[1], true);
    view.setFloat32(offset + 8, vertex[2], true);
    view.setUint8(offset + 12, vertex[3]);
    view.setUint8(offset + 13, vertex[4]);
    view.setUint8(offset + 14, vertex[5]);
    offset += stride;
  }
  return buffer;
}

describe("binary little-endian PLY point cloud parser", () => {
  it("parses positions and RGB colors", () => {
    const parsed = parsePointCloudPly(buildBinaryPly());
    expect(parsed.vertexCount).toBe(2);
    expect(Array.from(parsed.positions)).toEqual([1, 2, 3, -1.5, 0.25, 4.5]);
    expect(parsed.colors).toBeDefined();
    expect(parsed.colors![0]).toBeCloseTo(1.0);
    expect(parsed.colors![4]).toBeCloseTo(128 / 255);
    expect(parsed.colors![5]).toBeCloseTo(1.0);
  });

  it("rejects unsupported format and truncated files", () => {
    const ascii = new TextEncoder().encode("ply\nformat ascii 1.0\nelement vertex 1\nproperty float x\nproperty float y\nproperty float z\nend_header\n0 0 0\n");
    expect(() => parsePointCloudPly(ascii.buffer)).toThrow(/PLY_UNSUPPORTED_FORMAT/);
    const truncated = buildBinaryPly().slice(0, 40);
    expect(() => parsePointCloudPly(truncated)).toThrow(ViewerError);
  });
});
