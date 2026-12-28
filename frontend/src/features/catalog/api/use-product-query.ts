import { useQuery } from "@tanstack/react-query";

import type { ProductDetail } from "@/features/catalog/types/catalog";
import { apiClient } from "@/lib/api/client";

export async function fetchProduct(slug: string): Promise<ProductDetail> {
  const response = await apiClient.get<ProductDetail>(
    `/api/v1/product/${encodeURIComponent(slug)}`,
  );

  return response.data;
}

export function productQueryKey(slug: string) {
  return ["product", slug] as const;
}

export function useProductQuery(slug: string) {
  return useQuery({
    queryKey: productQueryKey(slug),
    queryFn: () => fetchProduct(slug),
    enabled: slug.length > 0,
    retry: false,
  });
}
