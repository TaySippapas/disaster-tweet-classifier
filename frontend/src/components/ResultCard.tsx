import type { PredictResponse } from "../lib/api";
import "./ResultCard.css";

export function ResultCard({ result }: { result: PredictResponse }) {
  const confidence = result.is_disaster ? result.score : 1 - result.score;
  const confidencePct = Math.round(confidence * 100);

  return (
    <div
      role="status"
      className={`result ${result.is_disaster ? "result--disaster" : "result--clear"}`}
    >
      <span className="result__dot" aria-hidden="true" />
      <div className="result__body">
        <div className="result__headline">
          <strong className="result__label">{result.label}</strong>
          <span className="result__score">{confidencePct}% confident</span>
        </div>
        <span className="result__hint">
          {result.is_disaster ? "Reads like a real emergency" : "No emergency signal here"}
        </span>
        <div className="result__bar">
          <div className="result__bar-fill" style={{ width: `${confidencePct}%` }} />
        </div>
      </div>
    </div>
  );
}
