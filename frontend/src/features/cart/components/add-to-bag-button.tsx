"use client";

import { Button } from "@/components/ui/button";
import { useProductQuery } from "@/features/catalog/api/use-product-query";
import { addCartLine } from "@/features/cart/lib/cart-storage";

type AddToBagButtonProps = {
  productSlug: string;
};

export function AddToBagButton({ productSlug }: AddToBagButtonProps) {
  const query = useProductQuery(productSlug);
  const variant = query.data?.variants.find((item) => item.stock > 0);

  return (
    <Button
      variant="outline"
      disabled={variant === undefined}
      onClick={() => {
        if (variant !== undefined) {
          addCartLine(variant.id, productSlug);
        }
      }}
    >
      {variant === undefined ? "Out of stock" : "Add to bag"}
    </Button>
  );
}
