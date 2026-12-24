"use client";

import { CircleAlert, CircleCheck, RefreshCw } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useHealthQuery } from "@/features/health/api/use-health-query";

export function HealthStatusCard() {
  const { data, isPending, isError, isSuccess, isFetching, refetch } =
    useHealthQuery();

  return (
    <Card className="w-full max-w-md text-left shadow-sm">
      <CardHeader>
        <div className="flex items-center justify-between gap-4">
          <CardTitle>Backend connection</CardTitle>
          {isPending ? (
            <Badge variant="secondary">Checking</Badge>
          ) : isError ? (
            <Badge variant="destructive">Offline</Badge>
          ) : (
            <Badge variant="outline">Online</Badge>
          )}
        </div>
        <CardDescription>
          Live status from the Aura Royale API.
        </CardDescription>
      </CardHeader>
      <CardContent>
        {isPending ? (
          <div className="space-y-2">
            <Skeleton className="h-4 w-40" />
            <Skeleton className="h-3 w-56" />
          </div>
        ) : isError ? (
          <div className="flex items-start gap-3 rounded-lg border border-destructive/20 bg-destructive/5 p-3 text-sm">
            <CircleAlert className="mt-0.5 size-4 shrink-0 text-destructive" />
            <div>
              <p className="font-medium">Could not reach the API.</p>
              <p className="text-muted-foreground">
                Make sure the FastAPI server is running on port 8000.
              </p>
            </div>
          </div>
        ) : isSuccess ? (
          <div className="flex items-start gap-3 rounded-lg border border-primary/20 bg-primary/5 p-3 text-sm">
            <CircleCheck className="mt-0.5 size-4 shrink-0 text-primary" />
            <div>
              <p className="font-medium">API status: {data.status}</p>
              <p className="text-muted-foreground">
                The FastAPI backend responded successfully.
              </p>
            </div>
          </div>
        ) : null}
      </CardContent>
      <CardFooter className="justify-end">
        <Button
          variant="outline"
          size="sm"
          onClick={() => refetch()}
          disabled={isFetching}
        >
          <RefreshCw className={isFetching ? "animate-spin" : undefined} />
          Check again
        </Button>
      </CardFooter>
    </Card>
  );
}
