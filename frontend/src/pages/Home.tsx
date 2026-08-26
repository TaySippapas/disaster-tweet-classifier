import { PredictForm } from "../components/PredictForm";

export function Home() {
  return (
    <main>
      <h1>Disaster Tweet Classifier</h1>
      <p>Paste a tweet and find out whether it describes a real disaster.</p>
      <PredictForm />
    </main>
  );
}
