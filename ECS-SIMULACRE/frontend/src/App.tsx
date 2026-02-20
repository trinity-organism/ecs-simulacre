import { Routes, Route } from "react-router-dom";
import Layout from "./components/Layout";
import GoalForm from "./components/GoalForm";
import KnowledgeGraph from "./components/KnowledgeGraph";
import RunHistory from "./components/RunHistory";

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<GoalForm />} />
        <Route path="graph" element={<KnowledgeGraph />} />
        <Route path="runs" element={<RunHistory />} />
      </Route>
    </Routes>
  );
}
