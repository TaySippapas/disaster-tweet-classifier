import type { PredictResponse } from "../lib/api";

export function ResultCard({ result }: { result: PredictResponse }) {
  return (
    <div role="status" className={`result-card ${result.is_disaster ? "disaster" : "not-disaster"}`}>
      <strong>{result.label}</strong>
    </div>
  );
}
