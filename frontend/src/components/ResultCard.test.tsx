import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import type { PredictResponse } from "../lib/api";
import { ResultCard } from "./ResultCard";

function result(overrides: Partial<PredictResponse> = {}): PredictResponse {
  return {
    text: "Massive wildfire near the highway",
    is_disaster: true,
    label: "disaster",
    score: 0.94,
    ...overrides,
  };
}

describe("ResultCard", () => {
  it("shows the disaster label and the score as confidence", () => {
    render(<ResultCard result={result()} />);

    const status = screen.getByRole("status");
    expect(status).toHaveTextContent("disaster");
    expect(status).toHaveTextContent("94% confident");
    expect(status).toHaveTextContent(/reads like a real emergency/i);
  });

  it("inverts the score into confidence for a non-disaster verdict", () => {
    render(<ResultCard result={result({ is_disaster: false, label: "not disaster", score: 0.12 })} />);

    const status = screen.getByRole("status");
    expect(status).toHaveTextContent("not disaster");
    expect(status).toHaveTextContent("88% confident");
    expect(status).toHaveTextContent(/no emergency signal here/i);
  });
});
