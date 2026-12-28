"use client";

import Link from "next/link";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { useOrders } from "@/features/auth/api/use-orders";
import { formatPricePaise } from "@/features/catalog/lib/catalog-format";

export default function OrdersPage() {
  const { data: orders, isPending, isError, error } = useOrders();

  if (isPending) {
    return (
      <main className="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-8 px-6 py-16">
        <h1 className="font-serif text-4xl font-semibold text-foreground">
          Your orders
        </h1>
        <p className="text-sm text-muted-foreground">Loading orders...</p>
      </main>
    );
  }

  if (isError || !orders) {
    return (
      <main className="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-8 px-6 py-16">
        <h1 className="font-serif text-4xl font-semibold text-foreground">
          Your orders
        </h1>
        <p className="text-sm text-muted-foreground">
          Order history is available after login.
        </p>
        <Link
          href="/login"
          className="text-sm font-medium text-primary underline-offset-4 hover:underline"
        >
          Go to login
        </Link>
      </main>
    );
  }

  return (
    <main className="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-8 px-6 py-16">
      <div className="space-y-2">
        <p className="text-xs font-semibold uppercase tracking-[0.3em] text-primary">
          Aura Royale
        </p>
        <h1 className="font-serif text-4xl font-semibold text-foreground">
          Your orders
        </h1>
        <p className="text-base leading-7 text-muted-foreground">
          Every fragrance you have purchased, with its payment status.
        </p>
      </div>
      {orders.length === 0 ? (
        <Card className="border border-border/70 shadow-sm">
          <CardContent className="flex flex-col items-center gap-3 py-12 text-center">
            <p className="font-medium text-foreground">
              No orders yet.
            </p>
            <p className="text-sm text-muted-foreground">
              Your completed orders will appear here.
            </p>
            <Link
              href="/products"
              className="text-sm font-medium text-primary underline-offset-4 hover:underline"
            >
              Explore the collection
            </Link>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-4">
          {orders.map((order) => (
            <Link
              key={order.id}
              href={`/orders/${order.id}`}
              className="block rounded-xl border border-border/70 bg-card p-5 shadow-sm outline-none transition-all hover:border-primary/40 focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
            >
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="space-y-1">
                  <p className="font-serif text-2xl font-semibold text-foreground">
                    {order.customer_name}
                  </p>
                  <p className="text-sm text-muted-foreground">
                    {order.customer_email}
                  </p>
                </div>
                <div className="flex items-center gap-3">
                  <Badge variant="secondary">{order.status}</Badge>
                  <p className="text-lg font-semibold text-foreground">
                    {formatPricePaise(order.total_paise)}
                  </p>
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </main>
  );
}
