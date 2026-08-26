import { useState } from "react";
import { predict, type PredictResponse } from "../lib/api";
import { ResultCard } from "./ResultCard";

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
    <form onSubmit={handleSubmit}>
      <label htmlFor="tweet-text">Tweet text</label>
      <textarea
        id="tweet-text"
        value={text}
        onChange={(event) => setText(event.target.value)}
        placeholder="Paste a tweet here..."
        required
      />
      <button type="submit" disabled={loading || text.trim().length === 0}>
        {loading ? "Classifying..." : "Classify"}
      </button>

      {error && <p role="alert">{error}</p>}
      {result && <ResultCard result={result} />}
    </form>
  );
}
