"use client";

import { CircleAlert, SearchX } from "lucide-react";
import { usePathname, useRouter, useSearchParams } from "next/navigation";

import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { useProductsQuery } from "@/features/catalog/api/use-products-query";
import {
  CATALOG_PAGE_SIZE,
  parseFragranceFamilyFilter,
  parsePositiveInteger,
  parseProductGenderFilter,
  parseProductSort,
  parseProductTypeFilter,
  parseRupeesToPaise,
  type FragranceFamilyFilter,
  type ProductGenderFilter,
  type ProductTypeFilter,
} from "@/features/catalog/lib/catalog-filters";
import { CatalogFilters } from "@/features/catalog/components/catalog-filters";
import { CatalogPagination } from "@/features/catalog/components/catalog-pagination";
import {
  ProductGrid,
  ProductGridSkeleton,
} from "@/features/catalog/components/product-grid";
import type { ProductListFilters, ProductSort } from "@/features/catalog/types/catalog";
import { getApiErrorMessage } from "@/lib/api/errors";

export function CatalogBrowser() {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();

  const search = searchParams.get("search") ?? "";
  const type = parseProductTypeFilter(searchParams.get("type"));
  const family = parseFragranceFamilyFilter(searchParams.get("family"));
  const gender = parseProductGenderFilter(searchParams.get("gender"));
  const minPrice = searchParams.get("minPrice") ?? "";
  const maxPrice = searchParams.get("maxPrice") ?? "";
  const inStockOnly = searchParams.get("inStock") === "true";
  const sort = parseProductSort(searchParams.get("sort"));
  const page = Math.max(1, parsePositiveInteger(searchParams.get("page")) ?? 1);

  const filters: ProductListFilters = {
    search: search.trim() || undefined,
    type,
    family,
    gender,
    minPricePaise: parseRupeesToPaise(minPrice || null),
    maxPricePaise: parseRupeesToPaise(maxPrice || null),
    inStockOnly,
    sort,
    page,
    pageSize: CATALOG_PAGE_SIZE,
  };

  const { data, isPending, isError, error, isFetching, refetch } =
    useProductsQuery(filters);

  const hasActiveFilters = Boolean(
    search ||
      type ||
      family ||
      gender ||
      minPrice ||
      maxPrice ||
      inStockOnly ||
      sort !== "newest",
  );

  function updateSearchParams(
    updates: Record<string, string | null>,
    resetPage = true,
  ) {
    const nextSearchParams = new URLSearchParams(searchParams.toString());

    Object.entries(updates).forEach(([key, value]) => {
      if (value === null || value === "") {
        nextSearchParams.delete(key);
      } else {
        nextSearchParams.set(key, value);
      }
    });

    if (resetPage && !("page" in updates)) {
      nextSearchParams.delete("page");
    }

    const queryString = nextSearchParams.toString();
    router.replace(queryString ? `${pathname}?${queryString}` : pathname, {
      scroll: false,
    });
  }

  function handlePageChange(nextPage: number) {
    const nextSearchParams = new URLSearchParams(searchParams.toString());

    if (nextPage <= 1) {
      nextSearchParams.delete("page");
    } else {
      nextSearchParams.set("page", String(nextPage));
    }

    const queryString = nextSearchParams.toString();
    router.replace(queryString ? `${pathname}?${queryString}` : pathname);
  }

  function handleReset() {
    router.replace(pathname, { scroll: false });
  }

  return (
    <div className="grid gap-8 lg:grid-cols-[17rem_1fr] lg:items-start">
      <CatalogFilters
        search={search}
        typeFilter={(type ?? "all") as ProductTypeFilter}
        familyFilter={(family ?? "all") as FragranceFamilyFilter}
        genderFilter={(gender ?? "all") as ProductGenderFilter}
        minPrice={minPrice}
        maxPrice={maxPrice}
        inStockOnly={inStockOnly}
        sort={sort}
        hasActiveFilters={hasActiveFilters}
        onApplyTextFilters={(nextFilters) =>
          updateSearchParams({
            search: nextFilters.search.trim() || null,
            minPrice: nextFilters.minPrice.trim() || null,
            maxPrice: nextFilters.maxPrice.trim() || null,
          })
        }
        onTypeChange={(value) =>
          updateSearchParams({ type: value === "all" ? null : value })
        }
        onFamilyChange={(value) =>
          updateSearchParams({ family: value === "all" ? null : value })
        }
        onGenderChange={(value) =>
          updateSearchParams({ gender: value === "all" ? null : value })
        }
        onInStockOnlyChange={(checked) =>
          updateSearchParams({ inStock: checked ? "true" : null })
        }
        onSortChange={(value: ProductSort) =>
          updateSearchParams({ sort: value === "newest" ? null : value })
        }
        onReset={handleReset}
      />

      <section aria-label="Products" className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <p className="text-sm text-muted-foreground">
            {isPending
              ? "Loading fragrances..."
              : data
                ? `${data.total} ${data.total === 1 ? "fragrance" : "fragrances"} found`
                : "Fragrances"}
          </p>
          {isFetching && !isPending ? (
            <span className="text-xs uppercase tracking-[0.18em] text-muted-foreground">
              Updating...
            </span>
          ) : null}
        </div>

        {isPending ? (
          <ProductGridSkeleton count={CATALOG_PAGE_SIZE} />
        ) : isError ? (
          <Card className="border border-destructive/20 shadow-sm">
            <CardContent className="flex flex-col items-center gap-4 py-12 text-center">
              <CircleAlert className="size-8 text-destructive" />
              <div className="space-y-1">
                <p className="font-medium text-foreground">
                  We could not load the collection.
                </p>
                <p className="text-sm text-muted-foreground">
                  {getApiErrorMessage(error)}
                </p>
              </div>
              <Button type="button" variant="outline" onClick={() => refetch()}>
                Try again
              </Button>
            </CardContent>
          </Card>
        ) : data && data.items.length === 0 ? (
          <Card className="border border-border/70 shadow-sm">
            <CardContent className="flex flex-col items-center gap-4 py-12 text-center">
              <SearchX className="size-8 text-muted-foreground" />
              <div className="space-y-1">
                <p className="font-medium text-foreground">
                  No fragrances match these filters.
                </p>
                <p className="text-sm text-muted-foreground">
                  Try a different search or clear a few filters.
                </p>
              </div>
              <Button type="button" variant="outline" onClick={handleReset}>
                Clear filters
              </Button>
            </CardContent>
          </Card>
        ) : data ? (
          <>
            <ProductGrid products={data.items} />
            <CatalogPagination
              page={data.page}
              pageSize={data.page_size}
              total={data.total}
              onPageChange={handlePageChange}
            />
          </>
        ) : null}
      </section>
    </div>
  );
}
