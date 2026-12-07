// Open a Flow project in the Flow Chrome window (the one the Flow MCP drives), so no one has to click it.
//   node _tools/flow_open.mjs <project-url | battle key>
// Battle keys: kargil, uri, saraighat, hydaspes. Needs Flow Studio running (Chrome with CDP on 127.0.0.1:9333).
import { createRequire } from "module";
import os from "os";
import path from "path";

const require = createRequire(path.join(os.homedir(), "flow-mcp", "package.json"));
const { chromium } = require("playwright-core");

const PROJECTS = {
  kargil: "https://flow.google.com/project/a625d922-4f40-4eae-aef3-a739c6bfb803",
  uri: "https://flow.google.com/project/19c2b76a-0003-4a26-84dc-9dbca7d0f505",
  saraighat: "https://flow.google.com/project/7e30e138-eeb5-45f8-b6ca-0b66f13cec3d",
  hydaspes: "https://flow.google.com/project/0f2cec92-bf29-4fda-90b6-ca7343e7aa63",
};
const arg = (process.argv[2] || "").trim();
const url = PROJECTS[arg.toLowerCase()] || arg;
if (!/^https:\/\/flow\.google\.com\/project\/[0-9a-f-]+$/.test(url)) {
  console.error("Usage: node _tools/flow_open.mjs <flow project url | " + Object.keys(PROJECTS).join(" | ") + ">");
  process.exit(2);
}
const port = Number(process.env.FLOW_MCP_CDP_PORT ?? 9333);
const browser = await chromium.connectOverCDP(`http://127.0.0.1:${port}`).catch(() => null);
if (!browser) {
  console.error(`Flow Chrome is not running (no CDP on ${port}). Start Flow Studio: node ~/flow-mcp/dist/studio.js`);
  process.exit(1);
}
const pages = browser.contexts().flatMap((c) => c.pages());
const page = pages.find((p) => p.url().startsWith("https://flow.google.com")) || pages[0];
if (page.url() !== url) await page.goto(url, { waitUntil: "domcontentloaded" });
console.log("Flow project open:", page.url());
// Leave Chrome running: the Flow MCP owns it. Only drop this script's connection.
process.exit(0);
