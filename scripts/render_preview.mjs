#!/usr/bin/env node
/**
 * Render an HTML page to PNG with Playwright, optionally test password clearing
 * and the email CTA link.
 *
 * Usage:
 *   node render_preview.mjs --page ./邮件.html --out ./预览.png --link-test
 *   node render_preview.mjs --page ./密码页.html --out ./预览.png --password-test
 *   node render_preview.mjs --page ./邮件.html --out ./预览-320.png --width 320
 *
 * Playwright is resolved from PLAYWRIGHT_BASE, the current directory, or the
 * skill directory. Run from a directory that has playwright installed if needed.
 */
import { createRequire } from "module";
import { fileURLToPath, pathToFileURL } from "url";
import path from "path";

const args = process.argv.slice(2);
const get = (name, fallback = "") => {
  const i = args.indexOf(name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const has = (name) => args.includes(name);

const pageArg = get("--page");
const outArg = get("--out");
if (!pageArg || !outArg) {
  console.error("usage: node render_preview.mjs --page <html> --out <png> [--password-test] [--link-test] [--width 760]");
  process.exit(2);
}

const scriptDir = path.dirname(fileURLToPath(import.meta.url));
const candidates = [
  process.env.PLAYWRIGHT_BASE,
  process.cwd(),
  path.resolve(scriptDir, ".."),
  path.resolve(scriptDir, "../.."),
].filter(Boolean);

let chromium;
for (const base of candidates) {
  try {
    const require = createRequire(path.join(base, "index.js"));
    ({ chromium } = require("playwright"));
    break;
  } catch {
    // try next candidate
  }
}
if (!chromium) {
  console.error("Playwright not found. Install it with `npm i playwright` in a local directory,");
  console.error("or set PLAYWRIGHT_BASE to a directory containing node_modules.");
  process.exit(2);
}

const pagePath = path.resolve(pageArg);
const outPath = path.resolve(outArg);
const width = parseInt(get("--width", "760"), 10);

const browser = await chromium.launch({ args: ["--no-sandbox"] });
const page = await browser.newPage({
  viewport: { width, height: 1000 },
  deviceScaleFactor: 2,
});

const requests = [];
page.on("request", (req) => requests.push(req.url()));

await page.goto(pathToFileURL(pagePath).href);
await page.waitForTimeout(300);

let result = { page: pagePath, out: outPath, width, external_requests: 0 };

if (has("--password-test")) {
  const values = await page.evaluate(() => {
    const ids = ["old", "new", "confirm"];
    ids.forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.value = id + "-demo";
    });
    return ids.map((id) => document.getElementById(id)?.value ?? null);
  });

  const button = page.locator("button.btn, button:has-text('确认修改')").first();
  await button.click();
  await page.waitForTimeout(300);

  const after = await page.evaluate(() =>
    ["old", "new", "confirm"].map((id) => document.getElementById(id)?.value ?? null)
  );

  result = {
    ...result,
    filled_before: values,
    values_after_click: after,
    cleared: after.every((v) => v === ""),
  };

  const afterOut = outPath.replace(/\.png$/i, "-after.png");
  await page.screenshot({ path: afterOut, fullPage: true });
  result.after_screenshot = afterOut;
} else {
  await page.screenshot({ path: outPath, fullPage: true });
}

if (has("--link-test")) {
  const link = page.locator('a[href$=".html"]').first();
  if ((await link.count()) === 0) {
    result.link = { ok: false, error: "no relative .html link found" };
  } else {
    const href = await link.getAttribute("href");
    await link.click();
    await page.waitForTimeout(400);
    const finalUrl = page.url();
    const target = href.split("/").pop();
    result.link = { href, final_url: finalUrl, ok: finalUrl.endsWith(target) };
  }
}

result.external_requests = requests.filter((u) => !u.startsWith("file:")).length;

await browser.close();

console.log(JSON.stringify(result, null, 2));

if (has("--password-test") && (!result.cleared || result.external_requests > 0)) {
  process.exit(1);
}
if (has("--link-test") && (!result.link || !result.link.ok)) {
  process.exit(1);
}
