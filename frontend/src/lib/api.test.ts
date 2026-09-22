import { afterEach, describe, expect, it, vi } from "vitest";
import { predict } from "./api";

describe("predict", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("POSTs the tweet text as JSON to /predict", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        text: "Fire downtown!",
        is_disaster: true,
        label: "disaster",
        score: 0.94,
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    await predict("Fire downtown!");

    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toMatch(/\/predict$/);
    expect(init.method).toBe("POST");
    expect(init.headers["Content-Type"]).toBe("application/json");
    expect(JSON.parse(init.body)).toEqual({ text: "Fire downtown!" });
  });

  it("returns the parsed response body", async () => {
    const body = {
      text: "Just a metaphor",
      is_disaster: false,
      label: "not disaster" as const,
      score: 0.03,
    };
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({ ok: true, json: async () => body }));

    await expect(predict("Just a metaphor")).resolves.toEqual(body);
  });

  it("throws with the status code when the response is not ok", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({ ok: false, status: 503 }));

    await expect(predict("anything")).rejects.toThrow(/503/);
  });
});
