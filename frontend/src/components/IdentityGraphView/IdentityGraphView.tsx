import { useMemo } from 'react';
import ReactFlow, { Background, Controls, Node, Edge, MarkerType } from 'reactflow';
import 'reactflow/dist/style.css';

interface IdentityGraphViewProps {
  graphData: {
    nodes: any[];
    edges: any[];
    inconsistencies: any[];
  };
}

export const IdentityGraphView = ({ graphData }: IdentityGraphViewProps) => {
  const nodes: Node[] = useMemo(() => {
    if (!graphData?.nodes) return [];
    
    // Simple layout algorithm for demo
    const personNodes = graphData.nodes.filter(n => n.type === 'person');
    const docNodes = graphData.nodes.filter(n => n.type === 'document');
    const fieldNodes = graphData.nodes.filter(n => n.type === 'field');

    const layoutedNodes: Node[] = [];
    
    personNodes.forEach((node, i) => {
      layoutedNodes.push({
        id: node.id,
        position: { x: 400, y: 50 },
        data: { label: node.label },
        style: { background: '#4f46e5', color: 'white', border: 'none', borderRadius: '8px', padding: '10px 20px', fontWeight: 'bold' }
      });
    });

    docNodes.forEach((node, i) => {
      layoutedNodes.push({
        id: node.id,
        position: { x: 200 + (i * 200), y: 150 },
        data: { label: node.label },
        style: { background: '#1e293b', color: 'white', border: '1px solid #334155', borderRadius: '4px', padding: '10px' }
      });
    });

    fieldNodes.forEach((node, i) => {
      // Highlight conflicting fields
      const isConflict = graphData.inconsistencies?.some(inc => inc.field === node.data.field);
      layoutedNodes.push({
        id: node.id,
        position: { x: 100 + (i % 4) * 200, y: 300 + Math.floor(i / 4) * 100 },
        data: { label: node.label },
        style: { 
          background: isConflict ? '#ef4444' : '#334155', 
          color: 'white', 
          border: 'none', 
          borderRadius: '4px', 
          fontSize: '12px' 
        }
      });
    });

    return layoutedNodes;
  }, [graphData]);

  const edges: Edge[] = useMemo(() => {
    if (!graphData?.edges) return [];
    return graphData.edges.map(e => ({
      id: `${e.source}-${e.target}-${e.label}`,
      source: e.source,
      target: e.target,
      label: e.label,
      animated: true,
      style: { stroke: '#475569' },
      markerEnd: { type: MarkerType.ArrowClosed, color: '#475569' }
    }));
  }, [graphData]);

  if (!graphData || !graphData.nodes || graphData.nodes.length === 0) {
    return <div className="h-64 flex items-center justify-center bg-surface-900 border border-surface-800 rounded-xl text-surface-400">Identity Graph not available</div>;
  }

  return (
    <div className="h-[500px] bg-surface-900 border border-surface-800 rounded-xl overflow-hidden">
      <ReactFlow nodes={nodes} edges={edges} fitView>
        <Background color="#334155" gap={16} />
        <Controls className="bg-surface-800 border-surface-700 fill-white" />
      </ReactFlow>
    </div>
  );
};
