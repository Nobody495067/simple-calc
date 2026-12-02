import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

const directory = readFileSync("public/calc/directory.html", "utf8");

describe("Uploaded ROM directory additions", () => {
  it("includes the supplied Mario Tennis Open Europe revision download", () => {
    expect(directory).toContain("Mario%20Tennis%20Open%20%28Europe%29%20%28En%2CFr%2CDe%2CEs%2CIt%2CNl%2CPt%2CRu%29%20%28Rev%201%29.zip");
  });
  it("keeps all 385 uploaded ROM entries together", () => {
    const additions = directory.split("<!-- UPLOADED-3DS-ADDITIONS -->")[1]?.split('<p class="note">')[0];
    expect(additions?.match(/<article class="rom-item">/g)).toHaveLength(385);
  });
});