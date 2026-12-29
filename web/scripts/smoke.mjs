// Starts the production build and checks that the public routes respond.
// Run after `npm run build`. It never signs in, so no real Supabase data is touched.
import { spawn } from "node:child_process";
import { createRequire } from "node:module";

const port = Number(process.env.SMOKE_PORT ?? 3210);
const base = `http://127.0.0.1:${port}`;
const next = createRequire(import.meta.url).resolve("next/dist/bin/next");

const server = spawn(process.execPath, [next, "start", "-p", String(port), "-H", "127.0.0.1"], {
    stdio: ["ignore", "ignore", "inherit"],
});

let exited = false;
server.on("exit", () => {
    exited = true;
});

async function waitForServer() {
    for (let attempt = 0; attempt < 60; attempt += 1) {
        if (exited) {
            throw new Error("next start exited early (is the port in use?)");
        }
        try {
            await fetch(base);
            return;
        } catch {
            await new Promise((resolve) => setTimeout(resolve, 500));
        }
    }
    throw new Error("next start did not respond within 30 seconds");
}

const checks = [
    { path: "/", status: [200] },
    { path: "/login", status: [200] },
    { path: "/signup", status: [200] },
    { path: "/forgot-password", status: [200] },
    { path: "/update-password", status: [200] },
    // 200 without Supabase settings, redirect to /login with them.
    { path: "/app", status: [200, 307] },
    { path: "/auth/callback", status: [307] },
];

let failures = 0;
try {
    await waitForServer();
    for (const { path, status } of checks) {
        const response = await fetch(base + path, { redirect: "manual" });
        const ok = status.includes(response.status);
        failures += ok ? 0 : 1;
        console.log(`${ok ? "ok  " : "FAIL"} ${response.status} ${path}`);
    }
} finally {
    server.kill();
}

process.exitCode = failures ? 1 : 0;
