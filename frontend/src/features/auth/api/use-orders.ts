import { useQuery } from "@tanstack/react-query";

import type { Order } from "@/features/auth/types/order";
import { apiClient } from "@/lib/api/client";

export function useOrders() {
  return useQuery({
    queryKey: ["orders"],
    queryFn: async () => {
      const response = await apiClient.get<Order[]>("/api/v1/order");
      return response.data;
    },
    retry: false,
  });
}

export function useOrderQuery(orderId: string) {
  return useQuery({
    queryKey: ["order", orderId],
    queryFn: async () => {
      const response = await apiClient.get<Order>(
        `/api/v1/order/${encodeURIComponent(orderId)}`,
      );
      return response.data;
    },
    enabled: orderId.length > 0,
    retry: false,
  });
}
