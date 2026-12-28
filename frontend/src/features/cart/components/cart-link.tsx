"use client";

import { ShoppingBag } from "lucide-react";
import Link from "next/link";

import { useCartLines } from "@/features/cart/hooks/use-cart";

export function CartLink() {
  const lines = useCartLines();
  const totalItems = lines.reduce(
    (sum, line) => sum + line.quantity,
    0,
  );

  return (
    <Link
      href="/cart"
      className="inline-flex items-center gap-2 rounded-sm text-sm font-medium text-muted-foreground outline-none transition-colors hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
    >
      <ShoppingBag className="size-4" />
      <span>Bag</span>
      {totalItems > 0 ? (
        <span className="rounded-full bg-primary px-2 py-0.5 text-xs font-semibold text-primary-foreground">
          {totalItems}
        </span>
      ) : null}
    </Link>
  );
}
