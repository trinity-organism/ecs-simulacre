import { useCallback, useEffect, useRef, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import cytoscape from "cytoscape";
import { fetchFullGraph } from "../api/client";
import ConceptDetail from "./ConceptDetail";

export default function KnowledgeGraph() {
  const containerRef = useRef<HTMLDivElement>(null);
  const cyRef = useRef<cytoscape.Core | null>(null);
  const [selected, setSelected] = useState<string | null>(null);
  const [search, setSearch] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["fullGraph"],
    queryFn: () => fetchFullGraph(200),
  });

  const initCy = useCallback(() => {
    if (!containerRef.current || !data) return;

    if (cyRef.current) cyRef.current.destroy();

    const elements: cytoscape.ElementDefinition[] = [
      ...data.nodes.map((n) => ({
        data: { id: n.id, label: n.label ?? n.id },
      })),
      ...data.edges.map((e, i) => ({
        data: {
          id: `e${i}`,
          source: e.source,
          target: e.target,
          label: e.relation,
        },
      })),
    ];

    cyRef.current = cytoscape({
      container: containerRef.current,
      elements,
      style: [
        {
          selector: "node",
          style: {
            label: "data(label)",
            "background-color": "#6c5ce7",
            color: "#e0e0e8",
            "font-size": "10px",
            "text-halign": "center",
            "text-valign": "bottom",
            "text-margin-y": 6,
            width: 24,
            height: 24,
          },
        },
        {
          selector: "node:selected",
          style: {
            "background-color": "#00b894",
            "border-width": 2,
            "border-color": "#fff",
          },
        },
        {
          selector: "node.highlighted",
          style: {
            "background-color": "#fdcb6e",
          },
        },
        {
          selector: "node.dimmed",
          style: {
            opacity: 0.25,
          },
        },
        {
          selector: "edge",
          style: {
            "curve-style": "bezier",
            "target-arrow-shape": "triangle",
            "arrow-scale": 0.8,
            "line-color": "#2a2a3a",
            "target-arrow-color": "#2a2a3a",
            width: 1,
            label: "data(label)",
            "font-size": "8px",
            color: "#8888a0",
            "text-rotation": "autorotate",
          },
        },
        {
          selector: "edge.dimmed",
          style: {
            opacity: 0.15,
          },
        },
      ],
      layout: { name: "cose", animate: false, nodeOverlap: 20 },
      minZoom: 0.2,
      maxZoom: 4,
    });

    cyRef.current.on("tap", "node", (evt) => {
      setSelected(evt.target.id());
    });

    cyRef.current.on("tap", (evt) => {
      if (evt.target === cyRef.current) setSelected(null);
    });
  }, [data]);

  useEffect(() => {
    initCy();
  }, [initCy]);

  // Search filter
  useEffect(() => {
    const cy = cyRef.current;
    if (!cy) return;

    if (!search.trim()) {
      cy.elements().removeClass("dimmed highlighted");
      return;
    }

    const q = search.toUpperCase();
    cy.nodes().forEach((node) => {
      const id = (node.id() ?? "").toUpperCase();
      const label = (node.data("label") ?? "").toUpperCase();
      if (id.includes(q) || label.includes(q)) {
        node.removeClass("dimmed").addClass("highlighted");
      } else {
        node.removeClass("highlighted").addClass("dimmed");
      }
    });
    cy.edges().addClass("dimmed");
  }, [search]);

  return (
    <div className="graph-page">
      <div className="graph-container">
        <div className="graph-search">
          <input
            type="text"
            placeholder="Search nodes..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        {isLoading && (
          <div style={{ padding: 20, color: "var(--text-muted)" }}>Loading graph...</div>
        )}
        <div ref={containerRef} style={{ width: "100%", height: "100%" }} />
      </div>
      <ConceptDetail conceptId={selected} />
    </div>
  );
}
