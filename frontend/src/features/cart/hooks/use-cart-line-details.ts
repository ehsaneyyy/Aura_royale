import { useQueries } from "@tanstack/react-query";

import { fetchProduct, productQueryKey } from "@/features/catalog/api/use-product-query";
import type { CartLine } from "@/features/cart/types";

export type CartLineDetail = {
  line: CartLine;
  product: Awaited<ReturnType<typeof fetchProduct>> | undefined;
};

export function useCartLineDetails(lines: CartLine[]) {
  const results = useQueries({
    queries: lines.map((line) => ({
      queryKey: productQueryKey(line.product_slug),
      queryFn: () => fetchProduct(line.product_slug),
    })),
  });

  return results.map((result, index) => ({
    line: lines[index],
    product: result.data,
  })) as CartLineDetail[];
}
