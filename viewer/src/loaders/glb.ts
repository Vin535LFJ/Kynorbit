import { Group } from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { ViewerError } from "../security";

export function parseGlb(buffer: ArrayBuffer): Promise<Group> {
  if (buffer.byteLength < 12) {
    return Promise.reject(new ViewerError("GLB_INVALID", "GLB buffer is too small"));
  }
  const magic = new TextDecoder("ascii").decode(new Uint8Array(buffer, 0, 4));
  if (magic !== "glTF") {
    return Promise.reject(new ViewerError("GLB_INVALID_MAGIC", `unexpected GLB magic: ${magic}`));
  }
  return new Promise((resolve, reject) => {
    const loader = new GLTFLoader();
    loader.parse(
      buffer,
      "",
      (gltf) => resolve(gltf.scene),
      (error) => {
        const message = error instanceof Error ? error.message : String(error);
        reject(new ViewerError("GLB_PARSE_FAILED", message));
      },
    );
  });
}
