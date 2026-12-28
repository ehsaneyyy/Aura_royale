"use client";

import { ShoppingBag } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import { useCurrentUser } from "@/features/auth/api/use-auth";
import { useAuthGate } from "@/features/auth/components/auth-gate-provider";
import { useCartLines } from "@/features/cart/hooks/use-cart";
import { getAccessToken } from "@/lib/auth/token-storage";

export function CartLink() {
  const router = useRouter();
  const lines = useCartLines();
  const { data: user, isPending } = useCurrentUser();
  const { requireAuth } = useAuthGate();
  const totalItems = lines.reduce(
    (sum, line) => sum + line.quantity,
    0,
  );
  const hasActiveSession =
    Boolean(user) || (isPending && Boolean(getAccessToken()));

  return (
    <Link
      href="/cart"
      onClick={(event) => {
        if (hasActiveSession) {
          return;
        }
        event.preventDefault();
        requireAuth(() => router.push("/cart"));
      }}
      className="inline-flex items-center gap-2 rounded-sm text-sm font-medium text-muted-foreground outline-none transition-colors hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
    >
      <ShoppingBag className="size-4" />
      <span>Bag</span>
      {hasActiveSession && totalItems > 0 ? (
        <span className="rounded-full bg-primary px-2 py-0.5 text-xs font-semibold text-primary-foreground">
          {totalItems}
        </span>
      ) : null}
    </Link>
  );
}
