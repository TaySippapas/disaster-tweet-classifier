import { useState } from "react";
import { predict, type PredictResponse } from "../lib/api";
import { ResultCard } from "./ResultCard";
import "./PredictForm.css";

export function PredictForm() {
  const [text, setText] = useState("");
  const [result, setResult] = useState<PredictResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const response = await predict(text);
      setResult(response);
    } catch {
      setError("Something went wrong while classifying this tweet. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <form className="form" onSubmit={handleSubmit}>
      <label className="form__label" htmlFor="tweet-text">
        Tweet text
      </label>
      <textarea
        id="tweet-text"
        className="form__textarea"
        value={text}
        onChange={(event) => setText(event.target.value)}
        placeholder="e.g. Massive wildfire spreading near the highway, evacuations underway"
        required
      />

      <div className="form__actions">
        <button type="submit" className="form__submit" disabled={loading || text.trim().length === 0}>
          {loading ? "Classifying…" : "Classify"}
        </button>
        {loading && <span className="form__status">Running the model, one moment…</span>}
      </div>

      {error && (
        <p role="alert" className="form__error">
          {error}
        </p>
      )}
      {result && <ResultCard result={result} />}
    </form>
  );
}
