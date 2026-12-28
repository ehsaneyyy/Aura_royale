"use client";

import {
  ArrowLeft,
  CircleAlert,
  PackageCheck,
  ShoppingBag,
} from "lucide-react";
import Link from "next/link";
import { useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useAuthGate } from "@/features/auth/components/auth-gate-provider";
import { useProductQuery } from "@/features/catalog/api/use-product-query";
import { ProductGallery } from "@/features/catalog/components/product-gallery";
import {
  FRAGRANCE_FAMILY_LABELS,
  formatPricePaise,
  formatSizeMl,
  GENDER_LABELS,
  PRODUCT_TYPE_LABELS,
} from "@/features/catalog/lib/catalog-format";
import { getApiErrorMessage, isNotFoundError } from "@/lib/api/errors";
import { cn } from "@/lib/utils";
import { addCartLine } from "@/features/cart/lib/cart-storage";

type ProductDetailViewProps = {
  slug: string;
};

const DEFAULT_VARIANT_SIZE_ML = 100;
const LOW_STOCK_THRESHOLD = 5;

export function ProductDetailSkeleton() {
  return (
    <div className="space-y-8">
      <Skeleton className="h-4 w-36" />
      <div className="grid gap-10 lg:grid-cols-2 lg:items-start">
        <Skeleton className="aspect-[4/5] w-full rounded-xl" />
        <div className="space-y-6">
          <div className="flex gap-2">
            <Skeleton className="h-5 w-24 rounded-full" />
            <Skeleton className="h-5 w-20 rounded-full" />
            <Skeleton className="h-5 w-16 rounded-full" />
          </div>
          <div className="space-y-3">
            <Skeleton className="h-3 w-28" />
            <Skeleton className="h-12 w-4/5" />
          </div>
          <div className="space-y-2">
            <Skeleton className="h-4 w-full" />
            <Skeleton className="h-4 w-full" />
            <Skeleton className="h-4 w-2/3" />
          </div>
          <Skeleton className="h-64 w-full rounded-xl" />
          <Skeleton className="h-36 w-full rounded-xl" />
        </div>
      </div>
    </div>
  );
}

function ProductNotFound() {
  return (
    <Card className="mx-auto max-w-lg border border-border/70 shadow-sm">
      <CardContent className="flex flex-col items-center gap-4 py-12 text-center">
        <CircleAlert className="size-8 text-muted-foreground" />
        <div className="space-y-1">
          <h1 className="font-serif text-3xl font-semibold text-foreground">
            Fragrance not found
          </h1>
          <p className="text-sm leading-6 text-muted-foreground">
            The fragrance you are looking for may have moved or is no longer
            available.
          </p>
        </div>
        <Button asChild>
          <Link href="/products">Back to collection</Link>
        </Button>
      </CardContent>
    </Card>
  );
}

export function ProductDetailView({ slug }: ProductDetailViewProps) {
  const { data: product, isPending, isError, error, refetch } =
    useProductQuery(slug);
  const { requireAuth } = useAuthGate();
  const [selectedVariantId, setSelectedVariantId] = useState<string | null>(
    null,
  );
  const [addedVariantId, setAddedVariantId] = useState<string | null>(null);

  if (isPending) {
    return <ProductDetailSkeleton />;
  }

  if (isError) {
    if (isNotFoundError(error)) {
      return <ProductNotFound />;
    }

    return (
      <Card className="mx-auto max-w-lg border border-destructive/20 shadow-sm">
        <CardHeader>
          <div className="flex items-center gap-3">
            <CircleAlert className="size-6 text-destructive" />
            <h1 className="font-serif text-2xl font-semibold text-foreground">
              We could not load this fragrance.
            </h1>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          <p className="text-sm text-muted-foreground">
            {getApiErrorMessage(error)}
          </p>
          <div className="flex flex-wrap gap-3">
            <Button type="button" onClick={() => refetch()}>
              Try again
            </Button>
            <Button asChild variant="outline">
              <Link href="/products">Back to collection</Link>
            </Button>
          </div>
        </CardContent>
      </Card>
    );
  }

  if (!product) {
    return <ProductNotFound />;
  }

  const variants = [...product.variants].sort(
    (a, b) => a.size_ml - b.size_ml,
  );
  const defaultVariant =
    variants.find(
      (variant) =>
        variant.size_ml === DEFAULT_VARIANT_SIZE_ML && variant.stock > 0,
    ) ??
    variants.find((variant) => variant.stock > 0) ??
    variants[0];
  const selectedVariant =
    variants.find((variant) => variant.id === selectedVariantId) ??
    defaultVariant;
  const selectedVariantInStock = (selectedVariant?.stock ?? 0) > 0;

  return (
    <div className="space-y-8">
      <Link
        href="/products"
        className="inline-flex items-center gap-2 rounded-sm text-sm font-medium text-muted-foreground outline-none transition-colors hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
      >
        <ArrowLeft className="size-4" />
        Back to collection
      </Link>

      <div className="grid gap-10 lg:grid-cols-2 lg:items-start">
        <ProductGallery
          images={product.images}
          productName={product.name}
          slug={product.slug}
        />

        <div className="space-y-7">
          <div className="space-y-4">
            <div className="flex flex-wrap items-center gap-2">
              <Badge variant="secondary">
                {PRODUCT_TYPE_LABELS[product.product_type]}
              </Badge>
              <Badge variant="outline">
                {FRAGRANCE_FAMILY_LABELS[product.fragrance_family]}
              </Badge>
              <Badge variant="outline">{GENDER_LABELS[product.gender]}</Badge>
            </div>
            <div className="space-y-2">
              <p className="text-xs font-semibold uppercase tracking-[0.28em] text-primary">
                {product.concentration}
              </p>
              <h1 className="font-serif text-4xl font-semibold leading-tight text-foreground sm:text-5xl">
                {product.name}
              </h1>
            </div>
            <p className="text-base leading-7 text-muted-foreground">
              {product.description}
            </p>
          </div>

          <div className="space-y-6 rounded-2xl border border-border/70 bg-card p-6 shadow-sm">
            <div className="flex flex-wrap items-baseline justify-between gap-3">
              <p className="text-xs font-semibold uppercase tracking-[0.22em] text-muted-foreground">
                From
              </p>
              <p className="font-serif text-4xl font-semibold text-foreground">
                {selectedVariant
                  ? formatPricePaise(selectedVariant.price_paise)
                  : "—"}
              </p>
            </div>
            {selectedVariant ? (
              <Badge
                variant={selectedVariantInStock ? "secondary" : "destructive"}
              >
                {selectedVariantInStock ? "In stock" : "Out of stock"}
              </Badge>
            ) : null}
            <div className="space-y-2">
              <p
                id="size-selector-label"
                className="text-xs uppercase tracking-[0.18em] text-muted-foreground"
              >
                Select size
              </p>
              <div
                role="group"
                aria-labelledby="size-selector-label"
                className="grid gap-3 sm:grid-cols-3"
              >
                {variants.map((variant) => {
                  const isSelected = selectedVariant?.id === variant.id;
                  const isOutOfStock = variant.stock <= 0;

                  return (
                    <button
                      key={variant.id}
                      type="button"
                      onClick={() => setSelectedVariantId(variant.id)}
                      disabled={isOutOfStock}
                      aria-pressed={isSelected}
                      className={cn(
                        "flex flex-col items-start gap-1 rounded-lg border px-4 py-3 text-left outline-none transition-all focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-45",
                        isSelected
                          ? "border-primary bg-primary/5 text-foreground shadow-sm"
                          : "border-border bg-background text-foreground hover:border-primary/50 hover:bg-secondary/60",
                      )}
                    >
                      <span className="text-sm font-semibold">
                        {formatSizeMl(variant.size_ml)}
                      </span>
                      <span className="text-sm text-muted-foreground">
                        {formatPricePaise(variant.price_paise)}
                      </span>
                      {isOutOfStock ? (
                        <span className="text-xs font-medium text-destructive">
                          Sold out
                        </span>
                      ) : null}
                    </button>
                  );
                })}
              </div>
            </div>

            {selectedVariant &&
            selectedVariant.stock > 0 &&
            selectedVariant.stock <= LOW_STOCK_THRESHOLD ? (
              <p className="flex items-center gap-2 text-xs text-primary">
                <PackageCheck className="size-4" />
                Only {selectedVariant.stock} left in this size.
              </p>
            ) : null}

            <div className="space-y-2">
              <Button
                type="button"
                size="lg"
                className="h-11 w-full"
                disabled={!selectedVariant || !selectedVariantInStock}
                onClick={() => {
                  if (selectedVariant && selectedVariantInStock) {
                    requireAuth(() => {
                      addCartLine(selectedVariant.id, product.slug);
                      setAddedVariantId(selectedVariant.id);
                    });
                  }
                }}
              >
                <ShoppingBag />
                {addedVariantId === selectedVariant?.id
                  ? "Added to bag"
                  : "Add to bag"}
              </Button>
              <p className="text-center text-xs text-muted-foreground">
                Added items can be reviewed in your bag.
              </p>
            </div>
          </div>

          <div className="space-y-4 rounded-xl border border-border/70 bg-card p-5 shadow-sm">
            <h2 className="font-serif text-2xl font-semibold text-foreground">
              Fragrance notes
            </h2>
            <dl className="space-y-3 text-sm">
              <div className="grid gap-1 sm:grid-cols-[5.5rem_1fr] sm:gap-4">
                <dt className="text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
                  Top
                </dt>
                <dd className="leading-6 text-foreground">
                  {product.top_notes}
                </dd>
              </div>
              <div className="grid gap-1 sm:grid-cols-[5.5rem_1fr] sm:gap-4">
                <dt className="text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
                  Heart
                </dt>
                <dd className="leading-6 text-foreground">
                  {product.heart_notes}
                </dd>
              </div>
              <div className="grid gap-1 sm:grid-cols-[5.5rem_1fr] sm:gap-4">
                <dt className="text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
                  Base
                </dt>
                <dd className="leading-6 text-foreground">
                  {product.base_notes}
                </dd>
              </div>
            </dl>
          </div>
        </div>
      </div>
    </div>
  );
}
