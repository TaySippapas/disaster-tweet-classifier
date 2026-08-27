import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Home } from "./Home";

describe("Home", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("shows the disaster result after a successful prediction", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          text: "Fire downtown!",
          is_disaster: true,
          label: "disaster",
          score: 0.94,
        }),
      }),
    );

    const user = userEvent.setup();
    render(<Home />);

    await user.type(screen.getByLabelText(/tweet text/i), "Fire downtown!");
    await user.click(screen.getByRole("button", { name: /classify/i }));

    await waitFor(() => {
      expect(screen.getByRole("status")).toHaveTextContent("disaster");
      expect(screen.getByRole("status")).toHaveTextContent("94% confident");
    });
  });

  it("shows an error message when the request fails", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({ ok: false, status: 500 }),
    );

    const user = userEvent.setup();
    render(<Home />);

    await user.type(screen.getByLabelText(/tweet text/i), "Some tweet");
    await user.click(screen.getByRole("button", { name: /classify/i }));

    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent(/something went wrong/i);
    });
  });
});
