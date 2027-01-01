// Build-time constants injected by esbuild (build.mjs).
declare const __BUILD__: string;
/** 40 hex digits, the same with `-dirty`, or "unknown". */
declare const __COMMIT__: string;

declare module "*.md" {
  const text: string;
  export default text;
}

declare module "*.html" {
  const text: string;
  export default text;
}

// Only present inside Max's node.script; main.ts falls back to a stub.
declare module "max-api" {
  const maxApi: {
    post(...args: unknown[]): void;
    outlet(...args: unknown[]): Promise<void> | void;
    addHandler(name: string, fn: (...args: unknown[]) => unknown): void;
  };
  export = maxApi;
}
