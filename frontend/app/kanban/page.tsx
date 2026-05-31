"use client";

import { useEffect, useState, useCallback } from "react";
import Link from "next/link";
import {
  Loader2,
  ExternalLink,
  MapPin,
  DollarSign,
  Briefcase,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { getKanbanBoard, updateApplicationStatus, type Application } from "@/lib/api";

const COLUMNS = [
  { key: "saved", label: "Saved", color: "border-t-blue-500" },
  { key: "applied", label: "Applied", color: "border-t-yellow-500" },
  { key: "interview", label: "Interview", color: "border-t-purple-500" },
  { key: "offer", label: "Offer", color: "border-t-green-500" },
  { key: "rejected", label: "Rejected", color: "border-t-red-500" },
];

export default function KanbanPage() {
  const [board, setBoard] = useState<Record<string, any[]>>({});
  const [loading, setLoading] = useState(true);
  const [draggingId, setDraggingId] = useState<number | null>(null);
  const [dragOverCol, setDragOverCol] = useState<string | null>(null);

  useEffect(() => { loadBoard(); }, []);

  async function loadBoard() {
    try {
      const data = await getKanbanBoard();
      setBoard(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  }

  const handleDragStart = useCallback((e: React.DragEvent, card: any) => {
    setDraggingId(card.id);
    e.dataTransfer.setData("text/plain", JSON.stringify(card));
    e.currentTarget.classList.add("opacity-50");
  }, []);

  const handleDragOver = useCallback((e: React.DragEvent, col: string) => {
    e.preventDefault();
    setDragOverCol(col);
  }, []);

  const handleDragLeave = useCallback(() => {
    setDragOverCol(null);
  }, []);

  const handleDrop = useCallback(async (e: React.DragEvent, targetStatus: string) => {
    e.preventDefault();
    setDragOverCol(null);
    setDraggingId(null);
    try {
      const card = JSON.parse(e.dataTransfer.getData("text/plain"));
      await updateApplicationStatus(card.job_id, targetStatus);
      await loadBoard();
    } catch (err) {
      console.error(err);
    }
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Kanban Board</h1>
          <p className="text-muted-foreground mt-1">
            Drag and drop to track your application progress
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
        {COLUMNS.map((col) => {
          const cards = board[col.key] || [];
          return (
            <div key={col.key} className="flex flex-col">
              <div className={cn("rounded-t-xl border border-b-0 bg-card pt-3 px-3 border-t-4", col.color)}>
                <div className="flex items-center justify-between mb-2">
                  <h3 className="font-semibold text-sm">{col.label}</h3>
                  <span className="text-xs text-muted-foreground bg-muted px-2 py-0.5 rounded-full">
                    {cards.length}
                  </span>
                </div>
              </div>
              <div
                className={cn(
                  "kanban-column rounded-b-xl rounded-t-none",
                  dragOverCol === col.key && "drag-over"
                )}
                onDragOver={(e) => handleDragOver(e, col.key)}
                onDragLeave={handleDragLeave}
                onDrop={(e) => handleDrop(e, col.key)}
              >
                {cards.length === 0 ? (
                  <div className="text-center py-8 text-xs text-muted-foreground">
                    Drop cards here
                  </div>
                ) : (
                  cards.map((card: any) => (
                    <div
                      key={card.id}
                      draggable
                      onDragStart={(e) => handleDragStart(e, card)}
                      className={cn(
                        "kanban-card cursor-grab active:cursor-grabbing",
                        draggingId === card.id && "opacity-50"
                      )}
                    >
                      <Link href={`/jobs/${card.job_id}`} className="block space-y-1.5">
                        <p className="text-sm font-semibold leading-tight line-clamp-2">
                          {card.title}
                        </p>
                        <p className="text-xs text-muted-foreground">{card.company}</p>
                        <div className="flex flex-wrap gap-1.5 text-[10px] text-muted-foreground">
                          {card.location && (
                            <span className="flex items-center gap-0.5">
                              <MapPin className="h-3 w-3" />
                              {card.location}
                            </span>
                          )}
                          {card.salary && (
                            <span className="flex items-center gap-0.5">
                              <DollarSign className="h-3 w-3" />
                              {card.salary}
                            </span>
                          )}
                        </div>
                        <div className="flex items-center justify-between pt-1">
                          <span
                            className={cn(
                              "text-xs font-bold",
                              card.match_score >= 80
                                ? "text-green-500"
                                : card.match_score >= 60
                                ? "text-yellow-500"
                                : "text-muted-foreground"
                            )}
                          >
                            {Math.round(card.match_score)}%
                          </span>
                          {card.url && (
                            <ExternalLink className="h-3 w-3 text-muted-foreground" />
                          )}
                        </div>
                      </Link>
                    </div>
                  ))
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
