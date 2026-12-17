export class ViewerError extends Error {
  code: string;

  constructor(code: string, message: string) {
    super(`${code}: ${message}`);
    this.name = "ViewerError";
    this.code = code;
  }
}

const URI_PATTERN = /^[A-Za-z0-9_-][A-Za-z0-9._-]*(?:\/[A-Za-z0-9_-][A-Za-z0-9._-]*)*$/;
const SCHEME_PATTERN = /^[A-Za-z][A-Za-z0-9+.-]*:/;

export function validateRelativeUri(uri: unknown): string {
  if (typeof uri !== "string" || uri.length === 0) {
    throw new ViewerError("URI_INVALID", "URI must be a non-empty string");
  }
  if (uri.includes("\\")) {
    throw new ViewerError("URI_INVALID", `backslashes are not allowed: ${uri}`);
  }
  if (uri.startsWith("/") || SCHEME_PATTERN.test(uri)) {
    throw new ViewerError("URI_ABSOLUTE", `absolute or scheme URI is not allowed: ${uri}`);
  }
  if (uri.includes("%")) {
    throw new ViewerError("URI_ENCODED", `percent-encoded URI is not allowed in v1: ${uri}`);
  }
  const parts = uri.split("/");
  if (parts.some((part) => part === "" || part === "." || part === "..")) {
    throw new ViewerError("URI_TRAVERSAL", `empty or dot path segment is not allowed: ${uri}`);
  }
  if (!URI_PATTERN.test(uri)) {
    throw new ViewerError("URI_INVALID", `URI does not match conservative relative-URI grammar: ${uri}`);
  }
  return uri;
}

export function resolvePackageUri(packageBaseUrl: string, relativeUri: string): string {
  validateRelativeUri(relativeUri);
  const normalizedBase = packageBaseUrl.endsWith("/") ? packageBaseUrl : `${packageBaseUrl}/`;
  const base = new URL(normalizedBase);
  const resolved = new URL(relativeUri, base);
  if (resolved.origin !== base.origin) {
    throw new ViewerError("URI_OUTSIDE_ROOT", `URI escapes package origin: ${relativeUri}`);
  }
  if (!resolved.pathname.startsWith(base.pathname)) {
    throw new ViewerError("URI_OUTSIDE_ROOT", `URI escapes package root: ${relativeUri}`);
  }
  const relative = resolved.pathname.slice(base.pathname.length);
  if (relative.split("/").some((part) => part === "..")) {
    throw new ViewerError("URI_OUTSIDE_ROOT", `URI escapes package root: ${relativeUri}`);
  }
  return resolved.toString();
}

export function normalizePackageBase(packagePath: string): string {
  if (!packagePath.startsWith("/") || !packagePath.endsWith("/")) {
    throw new ViewerError("PACKAGE_BASE_INVALID", "package path must start and end with '/'");
  }
  if (packagePath.includes("\\") || packagePath.includes("..") || packagePath.includes("%")) {
    throw new ViewerError("PACKAGE_BASE_INVALID", "package path contains unsafe characters");
  }
  return packagePath;
}
