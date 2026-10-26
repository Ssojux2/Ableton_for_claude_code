import { execFile } from "node:child_process";

/** Reads a generic password from the macOS login keychain. Never logs the value; null on any failure. */
export function readKeychain(service = "ableton-cc", timeoutMs = 5000): Promise<string | null> {
  return new Promise((resolve) => {
    execFile(
      "/usr/bin/security",
      ["find-generic-password", "-s", service, "-w"],
      { timeout: timeoutMs, encoding: "utf8" },
      (err, stdout) => {
        if (err) return resolve(null);
        const v = String(stdout).trim();
        resolve(v ? v : null);
      },
    );
  });
}
