"use client";

import { CircleAlert } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { useProductsQuery } from "@/features/catalog/api/use-products-query";
import {
  ProductGrid,
  ProductGridSkeleton,
} from "@/features/catalog/components/product-grid";
import { getApiErrorMessage } from "@/lib/api/errors";

export function FeaturedProducts() {
  const { data, isPending, isError, error, refetch } = useProductsQuery({
    sort: "newest",
    page: 1,
    pageSize: 3,
  });

  if (isPending) {
    return (
      <ProductGridSkeleton count={3} className="md:grid-cols-3 xl:grid-cols-3" />
    );
  }

  if (isError) {
    return (
      <Card className="border border-destructive/20 shadow-sm">
        <CardContent className="flex flex-col items-center gap-3 py-10 text-center">
          <CircleAlert className="size-6 text-destructive" />
          <p className="text-sm text-muted-foreground">
            {getApiErrorMessage(error)}
          </p>
          <Button type="button" variant="outline" onClick={() => refetch()}>
            Try again
          </Button>
        </CardContent>
      </Card>
    );
  }

  if (!data || data.items.length === 0) {
    return (
      <p className="text-sm text-muted-foreground">
        New fragrances are on their way.
      </p>
    );
  }

  return (
    <ProductGrid
      products={data.items}
      className="md:grid-cols-3 xl:grid-cols-3"
    />
  );
}
