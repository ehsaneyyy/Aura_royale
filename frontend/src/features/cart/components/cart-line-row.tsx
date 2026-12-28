"use client";

import { Minus, Plus, Trash2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import { formatPricePaise, formatSizeMl } from "@/features/catalog/lib/catalog-format";
import { setCartLineQuantity, removeCartLine } from "@/features/cart/lib/cart-storage";
import type { CartLine } from "@/features/cart/types";

type CartLineRowProps = {
  line: CartLine;
  productName: string;
  sizeLabel: string;
  unitPricePaise: number;
  onQuantityChange: (variantId: string, quantity: number) => void;
  onRemove: (variantId: string) => void;
};

export function CartLineRow({
  line,
  productName,
  sizeLabel,
  unitPricePaise,
  onQuantityChange,
  onRemove,
}: CartLineRowProps) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-border/70 bg-card p-5 shadow-sm">
      <div className="space-y-1">
        <p className="font-serif text-2xl font-semibold text-foreground">
          {productName}
        </p>
        <p className="text-sm text-muted-foreground">
          {sizeLabel} · {formatPricePaise(unitPricePaise)} each
        </p>
      </div>
      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2">
          <Button
            type="button"
            variant="outline"
            size="icon"
            aria-label="Decrease quantity"
            onClick={() =>
              onQuantityChange(
                line.variant_id,
                Math.max(1, line.quantity - 1),
              )
            }
          >
            <Minus className="size-4" />
          </Button>
        </div>
        <span className="min-w-6 text-center text-sm font-medium text-foreground">
          {line.quantity}
        </span>
        <Button
          type="button"
          variant="outline"
          size="icon"
          aria-label="Increase quantity"
          onClick={() => onQuantityChange(line.variant_id, line.quantity + 1)}
        >
          <Plus className="size-4" />
        </Button>
        <Button
          type="button"
          variant="ghost"
          size="icon"
          aria-label="Remove item"
          onClick={() => onRemove(line.variant_id)}
        >
          <Trash2 className="size-4" />
        </Button>
      </div>
    </div>
  );
}
