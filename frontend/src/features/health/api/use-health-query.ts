import { useQuery } from "@tanstack/react-query";

import type { HealthResponse } from "@/features/health/types/health";
import { apiClient } from "@/lib/api/client";

async function fetchBackendHealth(): Promise<HealthResponse> {
  const response = await apiClient.get<HealthResponse>("/health");
  return response.data;
}

export const backendHealthQueryKey = ["backend-health"] as const;

export function useHealthQuery() {
  return useQuery({
    queryKey: backendHealthQueryKey,
    queryFn: fetchBackendHealth,
    retry: 0,
  });
}
