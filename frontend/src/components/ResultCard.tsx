import type { PredictResponse } from "../lib/api";
import "./ResultCard.css";

export function ResultCard({ result }: { result: PredictResponse }) {
  return (
    <div
      role="status"
      className={`result ${result.is_disaster ? "result--disaster" : "result--clear"}`}
    >
      <span className="result__dot" aria-hidden="true" />
      <div className="result__body">
        <strong className="result__label">{result.label}</strong>
        <span className="result__hint">
          {result.is_disaster ? "Reads like a real emergency" : "No emergency signal here"}
        </span>
      </div>
    </div>
  );
}
