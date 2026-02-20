import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { tickGoal, runGoal, orchestrate, translateIntent } from "../api/client";
import ExecutionMonitor from "./ExecutionMonitor";

type Mode = "tick" | "run" | "orchestrate";

export default function GoalForm() {
  const [text, setText] = useState("");
  const [mode, setMode] = useState<Mode>("tick");
  const [depth, setDepth] = useState(2);
  const [breadth, setBreadth] = useState(6);
  const [result, setResult] = useState<unknown>(null);
  const [error, setError] = useState<string | null>(null);
  const [wsActive, setWsActive] = useState(false);
  const [wsSeed, setWsSeed] = useState("");

  const intentMutation = useMutation({
    mutationFn: (t: string) => translateIntent(t),
  });

  const goalMutation = useMutation({
    mutationFn: async () => {
      setError(null);
      setResult(null);
      if (mode === "tick") return tickGoal(text);
      if (mode === "run") return runGoal(text, depth);
      return orchestrate(text, depth, breadth);
    },
    onSuccess: (data) => setResult(data),
    onError: (err: Error) => setError(err.message),
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!text.trim()) return;

    if (mode === "orchestrate") {
      setWsSeed(text.trim());
      setWsActive(true);
      setResult(null);
      setError(null);
    } else {
      setWsActive(false);
      goalMutation.mutate();
    }
  };

  const handlePreview = () => {
    if (text.trim()) intentMutation.mutate(text.trim());
  };

  return (
    <>
      <form className="goal-form" onSubmit={handleSubmit}>
        <div className="form-row">
          <div className="form-group" style={{ flex: 1 }}>
            <label>{mode === "orchestrate" ? "Seed" : "Goal"}</label>
            <input
              type="text"
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="e.g. Build a cognitive ontology of the limbic system"
              style={{ width: "100%", minWidth: 0 }}
            />
          </div>
          <div className="form-group">
            <label>Mode</label>
            <select value={mode} onChange={(e) => setMode(e.target.value as Mode)}>
              <option value="tick">Tick</option>
              <option value="run">Run</option>
              <option value="orchestrate">Orchestrate</option>
            </select>
          </div>
        </div>

        <div className="form-row">
          {(mode === "run" || mode === "orchestrate") && (
            <div className="form-group">
              <label>Depth</label>
              <input
                type="number"
                value={depth}
                onChange={(e) => setDepth(Number(e.target.value))}
                min={1}
                max={mode === "orchestrate" ? 6 : 8}
              />
            </div>
          )}
          {mode === "orchestrate" && (
            <div className="form-group">
              <label>Breadth</label>
              <input
                type="number"
                value={breadth}
                onChange={(e) => setBreadth(Number(e.target.value))}
                min={1}
                max={12}
              />
            </div>
          )}
          <button type="button" onClick={handlePreview} disabled={!text.trim()}>
            Preview Intent
          </button>
          <button type="submit" disabled={!text.trim() || goalMutation.isPending}>
            {goalMutation.isPending ? "Running..." : "Execute"}
          </button>
        </div>
      </form>

      {intentMutation.data && (
        <div className="result-panel">
          <strong>Intent Preview</strong>
          {"\n"}Objective: {intentMutation.data.objective}
          {"\n"}Domain: {intentMutation.data.domain_hint}
          {"\n"}Formalism: {intentMutation.data.formalism}
          {"\n"}Uncertainty: {intentMutation.data.uncertainty_score.toFixed(2)}
        </div>
      )}

      {wsActive && (
        <ExecutionMonitor
          seed={wsSeed}
          depth={depth}
          breadth={breadth}
          onComplete={(data) => {
            setWsActive(false);
            setResult(data);
          }}
        />
      )}

      {error && <div className="result-panel error-text">{error}</div>}

      {result && !wsActive && (
        <div className="result-panel">
          {JSON.stringify(result, null, 2)}
        </div>
      )}
    </>
  );
}
