"use client";

import Link from "next/link";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { formatPricePaise } from "@/features/catalog/lib/catalog-format";
import { useOrderQuery } from "@/features/auth/api/use-orders";

type OrderDetailProps = {
  orderId: string;
};

export function OrderDetail({ orderId }: OrderDetailProps) {
  const { data: order, isPending, isError } = useOrderQuery(orderId);

  if (isPending) {
    return (
      <main className="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-8 px-6 py-16">
        <p className="text-sm text-muted-foreground">Loading order...</p>
      </main>
    );
  }

  if (isError || !order) {
    return (
      <main className="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-8 px-6 py-16">
        <p className="text-sm text-muted-foreground">
          Order could not be loaded.
        </p>
        <Link
          href="/orders"
          className="text-sm font-medium text-primary underline-offset-4 hover:underline"
        >
          Back to orders
        </Link>
      </main>
    );
  }

  return (
    <main className="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-8 px-6 py-16">
      <div className="space-y-2">
        <Link
          href="/orders"
          className="text-sm font-medium text-muted-foreground underline-offset-4 hover:text-foreground hover:underline"
        >
          Back to orders
        </Link>
        <div className="flex flex-wrap items-center gap-3">
          <h1 className="font-serif text-4xl font-semibold text-foreground">
            Order {order.id.slice(0, 8)}
          </h1>
          <Badge variant="secondary">{order.status}</Badge>
        </div>
      </div>
      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="border border-border/70 shadow-sm">
          <CardContent className="space-y-4">
            <h2 className="font-serif text-2xl font-semibold text-foreground">
              Details
            </h2>
            <dl className="space-y-3 text-sm">
              <div className="grid gap-1 sm:grid-cols-[8rem_1fr]">
                <dt className="text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
                  Name
                </dt>
                <dd className="text-foreground">{order.customer_name}</dd>
              </div>
              <div className="grid gap-1 sm:grid-cols-[8rem_1fr]">
                <dt className="text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
                  Email
                </dt>
                <dd className="text-foreground">{order.customer_email}</dd>
              </div>
              <div className="grid gap-1 sm:grid-cols-[8rem_1fr]">
                <dt className="text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
                  Phone
                </dt>
                <dd className="text-foreground">{order.customer_phone}</dd>
              </div>
              <div className="grid gap-1 sm:grid-cols-[8rem_1fr]">
                <dt className="text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
                  Address
                </dt>
                <dd className="text-foreground">{order.shipping_address}</dd>
              </div>
            </dl>
          </CardContent>
        </Card>
        <Card className="border border-border/70 shadow-sm">
          <CardContent className="space-y-4">
            <h2 className="font-serif text-2xl font-semibold text-foreground">
              Totals
            </h2>
            <dl className="space-y-2 text-sm">
              <div className="flex justify-between">
                <dt className="text-muted-foreground">Subtotal</dt>
                <dd className="text-foreground">
                  {formatPricePaise(order.subtotal_paise)}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-muted-foreground">Shipping</dt>
                <dd className="text-foreground">
                  {order.shipping_paise > 0
                    ? formatPricePaise(order.shipping_paise)
                    : "Free"}
                </dd>
              </div>
              <div className="flex justify-between border-t border-border/70 pt-2">
                <dt className="font-medium text-foreground">Total</dt>
                <dd className="font-medium text-foreground">
                  {formatPricePaise(order.total_paise)}
                </dd>
              </div>
            </dl>
          </CardContent>
        </Card>
      </div>
      <Card className="border border-border/70 shadow-sm">
        <CardContent className="space-y-4">
          <h2 className="font-serif text-2xl font-semibold text-foreground">
            Items
          </h2>
          <ul className="space-y-2 text-sm">
            {order.items.map((item) => (
              <li
                key={item.variant_id}
                className="flex flex-wrap items-center justify-between gap-3 border-b border-border/70 pb-2 last:border-0"
              >
                <span className="text-foreground">
                  {item.product_name} · {item.size_ml} ml
                </span>
                <span className="text-muted-foreground">
                  Qty {item.quantity} ·{" "}
                  {formatPricePaise(item.unit_price_paise * item.quantity)}
                </span>
              </li>
            ))}
          </ul>
        </CardContent>
      </Card>
    </main>
  );
}
