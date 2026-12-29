// Starts the production build and checks that the public routes respond.
// Run after `npm run build`. It never signs in, so no real Supabase data is touched.
import { spawn } from "node:child_process";
import { createRequire } from "node:module";

const port = Number(process.env.SMOKE_PORT ?? 3210);
const base = `http://127.0.0.1:${port}`;
const next = createRequire(import.meta.url).resolve("next/dist/bin/next");

const server = spawn(process.execPath, [next, "start", "-p", String(port), "-H", "127.0.0.1"], {
    stdio: ["ignore", "pipe", "inherit"],
});

// Wait for our own server to say it is ready, so another process already
// listening on the port cannot answer the checks in its place.
function waitForServer() {
    return new Promise((resolve, reject) => {
        const timer = setTimeout(() => reject(new Error("next start was not ready within 30 seconds")), 30_000);
        let output = "";
        server.stdout.on("data", (chunk) => {
            output += chunk;
            if (output.includes("Ready")) {
                clearTimeout(timer);
                resolve();
            }
        });
        server.on("exit", () => {
            clearTimeout(timer);
            reject(new Error("next start exited early (is the port in use?)"));
        });
    });
}

const checks = [
    { path: "/", expected: [200] },
    { path: "/login", expected: [200] },
    { path: "/signup", expected: [200] },
    { path: "/forgot-password", expected: [200] },
    { path: "/update-password", expected: [200] },
    { path: "/privacy", expected: [200] },
    // 200 without Supabase settings, redirect to /login with them.
    { path: "/app", expected: [200, 307] },
    { path: "/auth/callback", expected: [307] },
];

let failures = 0;
try {
    await waitForServer();
    for (const { path, expected } of checks) {
        const response = await fetch(base + path, { redirect: "manual", signal: AbortSignal.timeout(10_000) });
        const ok = expected.includes(response.status);
        failures += ok ? 0 : 1;
        console.log(`${ok ? "ok  " : "FAIL"} ${response.status} ${path}`);
    }
} finally {
    server.kill();
}

process.exitCode = failures ? 1 : 0;
