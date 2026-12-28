"use client";

import { useEffect, useState } from "react";

import {
  CART_CHANGE_EVENT,
  loadCartLines,
} from "@/features/cart/lib/cart-storage";
import type { CartLine } from "@/features/cart/types";

export function useCartLines(): CartLine[] {
  const [lines, setLines] = useState<CartLine[]>([]);

  useEffect(() => {
    const sync = () => setLines(loadCartLines());
    sync();
    window.addEventListener(CART_CHANGE_EVENT, sync);
    return () => window.removeEventListener(CART_CHANGE_EVENT, sync);
  }, []);

  return lines;
}
