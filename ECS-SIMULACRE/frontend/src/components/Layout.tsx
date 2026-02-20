import { NavLink, Outlet } from "react-router-dom";
import HealthStatus from "./HealthStatus";

export default function Layout() {
  return (
    <div className="layout">
      <div className="topbar">
        <h1>ECS-SIMULACRE</h1>
        <HealthStatus />
      </div>

      <nav className="sidebar">
        <NavLink to="/" className={({ isActive }) => (isActive ? "active" : "")} end>
          Goal Runner
        </NavLink>
        <NavLink to="/graph" className={({ isActive }) => (isActive ? "active" : "")}>
          Knowledge Graph
        </NavLink>
        <NavLink to="/runs" className={({ isActive }) => (isActive ? "active" : "")}>
          Run History
        </NavLink>
      </nav>

      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}
