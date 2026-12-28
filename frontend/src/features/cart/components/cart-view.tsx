"use client";

import Link from "next/link";

import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { useCurrentUser } from "@/features/auth/api/use-auth";
import { AuthRequiredPanel } from "@/features/auth/components/auth-required-panel";
import { formatPricePaise, formatSizeMl } from "@/features/catalog/lib/catalog-format";
import { removeCartLine, setCartLineQuantity } from "@/features/cart/lib/cart-storage";
import { useCartLineDetails } from "@/features/cart/hooks/use-cart-line-details";
import { useCartLines } from "@/features/cart/hooks/use-cart";
import { CartLineRow } from "@/features/cart/components/cart-line-row";

export function CartView() {
  const lines = useCartLines();
  const details = useCartLineDetails(lines);
  const { data: user, isPending: isAuthPending } = useCurrentUser();

  if (isAuthPending) {
    return (
      <main className="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-8 px-6 py-16">
        <h1 className="font-serif text-4xl font-semibold text-foreground">
          Your bag
        </h1>
        <p className="text-sm text-muted-foreground">
          Checking your session...
        </p>
      </main>
    );
  }

  if (!user) {
    return (
      <AuthRequiredPanel
        title="Your bag"
        description="Create an account or sign in to view and manage your bag."
        redirectTo="/cart"
      />
    );
  }

  if (lines.length === 0) {
    return (
      <div className="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-8 px-6 py-16">
        <h1 className="font-serif text-4xl font-semibold text-foreground">
          Your bag
        </h1>
        <Card className="border border-border/70 shadow-sm">
          <CardContent className="flex flex-col items-center gap-3 py-12 text-center">
            <p className="font-medium text-foreground">
              Your bag is empty.
            </p>
            <p className="text-sm text-muted-foreground">
              Add a fragrance from the collection to begin.
            </p>
            <Link
              href="/products"
              className="text-sm font-medium text-primary underline-offset-4 hover:underline"
            >
              Explore the collection
            </Link>
          </CardContent>
        </Card>
      </div>
    );
  }

  const resolvedRows = details.map(({ line, product }) => ({
    line,
    product,
    variant: product?.variants.find((item) => item.id === line.variant_id),
  }));
  const totalCount = resolvedRows.reduce(
    (sum, { line, variant }) => (variant ? sum + line.quantity : sum),
    0,
  );
  const totalPaise = resolvedRows.reduce(
    (sum, { line, variant }) =>
      variant ? sum + variant.price_paise * line.quantity : sum,
    0,
  );
  const rows = resolvedRows.map(({ line, product, variant }) => {
    if (!variant) {
      return (
        <p
          key={line.variant_id}
          className="rounded-xl border border-border/70 bg-card p-5 text-sm text-muted-foreground shadow-sm"
        >
          This item is no longer available.
        </p>
      );
    }
    return (
      <CartLineRow
        key={line.variant_id}
        line={line}
        productName={product?.name ?? line.product_slug}
        sizeLabel={formatSizeMl(variant.size_ml)}
        unitPricePaise={variant.price_paise}
        onQuantityChange={setCartLineQuantity}
        onRemove={removeCartLine}
      />
    );
  });

  return (
    <div className="mx-auto flex w-full max-w-6xl flex-1 flex-col gap-8 px-6 py-16">
      <div className="max-w-2xl space-y-2">
        <p className="text-xs font-semibold uppercase tracking-[0.3em] text-primary">
          Aura Royale
        </p>
        <h1 className="font-serif text-4xl font-semibold leading-tight text-foreground sm:text-5xl">
          Your bag
        </h1>
        <p className="text-base leading-7 text-muted-foreground">
          Review your selections before checkout.
        </p>
      </div>
      <div className="grid gap-8 lg:grid-cols-[1fr_17rem] lg:items-start">
        <div className="space-y-4">{rows}</div>
        <aside className="space-y-4 rounded-2xl border border-border/70 bg-card p-6 shadow-sm">
          <h2 className="font-serif text-2xl font-semibold text-foreground">
            Summary
          </h2>
          <div className="flex items-center justify-between text-sm text-muted-foreground">
            <span>Items</span>
            <span className="text-foreground">{totalCount}</span>
          </div>
          <div className="flex items-center justify-between border-t border-border/70 pt-4 text-base">
            <span className="font-medium text-foreground">Total</span>
            <span className="font-medium text-foreground">
              {formatPricePaise(totalPaise)}
            </span>
          </div>
          <p className="text-xs text-muted-foreground">
            Shipping is free on every order.
          </p>
          <Button asChild className="h-11 w-full">
            <Link href="/checkout">Proceed to checkout</Link>
          </Button>
        </aside>
      </div>
    </div>
  );
}
