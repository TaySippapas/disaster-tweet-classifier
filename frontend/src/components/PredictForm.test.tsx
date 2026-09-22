import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { PredictForm } from "./PredictForm";

function stubFetch(response: unknown, ok = true) {
  const fetchMock = vi.fn().mockResolvedValue({ ok, status: ok ? 200 : 500, json: async () => response });
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

describe("PredictForm", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("disables the submit button until the tweet field has text", async () => {
    const user = userEvent.setup();
    render(<PredictForm />);

    const button = screen.getByRole("button", { name: /classify/i });
    expect(button).toBeDisabled();

    await user.type(screen.getByLabelText(/tweet text/i), "Flooding on Main St");
    expect(button).toBeEnabled();
  });

  it("sends the typed text to the API", async () => {
    const fetchMock = stubFetch({
      text: "Flooding on Main St",
      is_disaster: true,
      label: "disaster",
      score: 0.9,
    });

    const user = userEvent.setup();
    render(<PredictForm />);

    await user.type(screen.getByLabelText(/tweet text/i), "Flooding on Main St");
    await user.click(screen.getByRole("button", { name: /classify/i }));

    await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(1));
    expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual({ text: "Flooding on Main St" });
  });

  it("clears a previous error once a later request succeeds", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({ ok: false, status: 500 }));

    const user = userEvent.setup();
    render(<PredictForm />);

    await user.type(screen.getByLabelText(/tweet text/i), "Flooding on Main St");
    await user.click(screen.getByRole("button", { name: /classify/i }));
    await waitFor(() => expect(screen.getByRole("alert")).toBeInTheDocument());

    stubFetch({ text: "Flooding on Main St", is_disaster: true, label: "disaster", score: 0.9 });
    await user.click(screen.getByRole("button", { name: /classify/i }));

    await waitFor(() => {
      expect(screen.queryByRole("alert")).not.toBeInTheDocument();
      expect(screen.getByRole("status")).toHaveTextContent("disaster");
    });
  });
});
