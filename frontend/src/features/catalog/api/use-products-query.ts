import { keepPreviousData, useQuery } from "@tanstack/react-query";

import type {
  ProductListFilters,
  ProductListResponse,
} from "@/features/catalog/types/catalog";
import { apiClient } from "@/lib/api/client";

function buildProductQueryParams(filters: ProductListFilters) {
  return {
    search: filters.search?.trim() || undefined,
    type: filters.type,
    family: filters.family,
    gender: filters.gender,
    min_price_paise: filters.minPricePaise,
    max_price_paise: filters.maxPricePaise,
    in_stock_only: filters.inStockOnly || undefined,
    sort: filters.sort ?? "newest",
    page: filters.page ?? 1,
    page_size: filters.pageSize ?? 12,
  };
}

async function fetchProducts(
  filters: ProductListFilters,
): Promise<ProductListResponse> {
  const response = await apiClient.get<ProductListResponse>("/api/v1/product", {
    params: buildProductQueryParams(filters),
  });

  return response.data;
}

export function productsQueryKey(filters: ProductListFilters) {
  return ["products", buildProductQueryParams(filters)] as const;
}

export function useProductsQuery(filters: ProductListFilters = {}) {
  return useQuery({
    queryKey: productsQueryKey(filters),
    queryFn: () => fetchProducts(filters),
    placeholderData: keepPreviousData,
  });
}
