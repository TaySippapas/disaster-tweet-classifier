import { PredictForm } from "../components/PredictForm";
import "./Home.css";

export function Home() {
  return (
    <main className="page">
      <div className="page__inner">
        <p className="page__eyebrow">Disaster tweet classifier</p>
        <h1 className="page__title">Is this a real emergency?</h1>
        <p className="page__subtitle">Paste a tweet to find out.</p>
        <div className="page__panel">
          <PredictForm />
        </div>
      </div>
    </main>
  );
}
