import { ArrowUpRight } from "lucide-react";
import Image from "next/image";
import Link from "next/link";

import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import {
  FRAGRANCE_FAMILY_LABELS,
  formatPricePaise,
  PRODUCT_TYPE_LABELS,
  productImagePath,
} from "@/features/catalog/lib/catalog-format";
import type { ProductListItem } from "@/features/catalog/types/catalog";
import { AddToBagButton } from "@/features/cart/components/add-to-bag-button";

type ProductCardProps = {
  product: ProductListItem;
};

export function ProductCard({ product }: ProductCardProps) {
  return (
    <Card className="group h-full gap-0 overflow-hidden border border-border/70 bg-card py-0 shadow-sm transition-all duration-300 hover:-translate-y-1 hover:shadow-md">
      <Link
        href={`/products/${product.slug}`}
        className="flex h-full flex-col rounded-xl outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
      >
        <div className="relative aspect-[4/5] overflow-hidden bg-muted">
          <Image
            src={product.image_url ?? productImagePath(product.slug)}
            alt={product.name}
            fill
            unoptimized
            sizes="(min-width: 1280px) 360px, (min-width: 640px) 50vw, 100vw"
            className="object-cover transition-transform duration-500 group-hover:scale-[1.03]"
          />
          <div className="absolute left-3 top-3 flex flex-wrap gap-2">
            <Badge variant="secondary">
              {PRODUCT_TYPE_LABELS[product.product_type]}
            </Badge>
            {!product.in_stock ? (
              <Badge variant="destructive">Out of stock</Badge>
            ) : null}
          </div>
        </div>
        <div className="flex flex-1 flex-col gap-3 p-5">
          <div className="space-y-1.5">
            <p className="text-xs font-medium uppercase tracking-[0.18em] text-muted-foreground">
              {FRAGRANCE_FAMILY_LABELS[product.fragrance_family]} ·{" "}
              {product.concentration}
            </p>
            <h2 className="font-serif text-2xl font-semibold leading-tight text-foreground">
              {product.name}
            </h2>
            <p className="line-clamp-2 text-sm leading-6 text-muted-foreground">
              Top notes: {product.top_notes}
            </p>
          </div>
          <div className="mt-auto flex items-end justify-between gap-4 pt-2">
            <div>
              <p className="text-xs text-muted-foreground">Starting at</p>
              <p className="text-base font-semibold text-foreground">
                {formatPricePaise(product.starting_price_paise)}
              </p>
            </div>
            <span className="inline-flex items-center gap-1 text-sm font-medium text-primary">
              View
              <ArrowUpRight className="size-4 transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
            </span>
          </div>
        </div>
      </Link>
      <div className="border-t p-4">
        <AddToBagButton productSlug={product.slug} />
      </div>
    </Card>
  );
}
