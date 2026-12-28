"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { apiClient } from "@/lib/api/client";
import { getApiErrorMessage } from "@/lib/api/errors";
import { getAccessToken } from "@/lib/auth/token-storage";
import { formatPricePaise } from "@/features/catalog/lib/catalog-format";
import { useCartLineDetails } from "@/features/cart/hooks/use-cart-line-details";
import { useCartLines } from "@/features/cart/hooks/use-cart";
import {
  clearCartLines,
} from "@/features/cart/lib/cart-storage";
import {
  useCurrentUser,
} from "@/features/auth/api/use-auth";
import { AuthRequiredPanel } from "@/features/auth/components/auth-required-panel";
import type {
  OrderCreateResponse,
} from "@/features/auth/types/order";

type CheckoutFormState = {
  customer_name: string;
  customer_email: string;
  customer_phone: string;
  shipping_address: string;
};

function loadRazorpayScript(): Promise<void> {
  return new Promise((resolve, reject) => {
    if (window.Razorpay) {
      resolve();
      return;
    }
    const existing = document.querySelector<HTMLScriptElement>(
      'script[src="https://checkout.razorpay.com/v1/checkout.js"]',
    );
    if (existing) {
      existing.addEventListener("load", () => resolve(), { once: true });
      existing.addEventListener(
        "error",
        () => reject(new Error("Razorpay checkout script failed")),
        { once: true },
      );
      return;
    }
    const script = document.createElement("script");
    script.src = "https://checkout.razorpay.com/v1/checkout.js";
    script.onload = () => resolve();
    script.onerror = () => reject(new Error("Razorpay checkout script failed"));
    document.head.appendChild(script);
  });
}

export function CheckoutView() {
  const router = useRouter();
  const lines = useCartLines();
  const details = useCartLineDetails(lines);
  const { data: user, isPending: isAuthPending } = useCurrentUser();

  const [formEdits, setFormEdits] = useState<Partial<CheckoutFormState>>({});
  const form: CheckoutFormState = {
    customer_name: formEdits.customer_name ?? user?.full_name ?? "",
    customer_email: formEdits.customer_email ?? user?.email ?? "",
    customer_phone: formEdits.customer_phone ?? "",
    shipping_address: formEdits.shipping_address ?? "",
  };
  const [order, setOrder] = useState<OrderCreateResponse | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [paymentState, setPaymentState] = useState<
    "idle" | "processing" | "done" | "failed"
  >("idle");

  const resolvedItems = details.flatMap(({ line, product }) => {
    const variant = product?.variants.find(
      (item) => item.id === line.variant_id,
    );
    return variant ? [{ line, product, variant }] : [];
  });
  const totalPaise = resolvedItems.reduce(
    (sum, { line, variant }) =>
      sum + variant.price_paise * line.quantity,
    0,
  );
  const orderedItems = resolvedItems.map(({ line, product, variant }) => (
    <div
      key={line.variant_id}
      className="flex flex-wrap items-center justify-between gap-2 text-sm"
    >
      <span className="text-foreground">
        {product?.name ?? line.product_slug} · Qty {line.quantity}
      </span>
      <span className="text-muted-foreground">
        {formatPricePaise(variant.price_paise * line.quantity)}
      </span>
    </div>
  ));

  if (isAuthPending) {
    return (
      <main className="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-8 px-6 py-16">
        <h1 className="font-serif text-4xl font-semibold text-foreground">
          Checkout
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
        title="Checkout"
        description="Create an account or sign in to continue to checkout."
        redirectTo="/checkout"
      />
    );
  }

  if (lines.length === 0) {
    return (
      <main className="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-8 px-6 py-16">
        <h1 className="font-serif text-4xl font-semibold text-foreground">
          Checkout
        </h1>
        <p className="text-sm text-muted-foreground">
          Your bag is empty.
        </p>
        <Button asChild className="w-fit">
          <Link href="/products">Browse fragrances</Link>
        </Button>
      </main>
    );
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setIsSubmitting(true);
    try {
      const response = await apiClient.post<OrderCreateResponse>(
        "/api/v1/order",
        {
          customer_name: form.customer_name,
          customer_email: form.customer_email,
          customer_phone: form.customer_phone,
          shipping_address: form.shipping_address,
          items: lines.map((line) => ({
            variant_id: line.variant_id,
            quantity: line.quantity,
          })),
        },
      );
      setOrder(response.data);
    } catch (submitError) {
      setError(
        getApiErrorMessage(
          submitError,
          "Could not create the order. Please try again.",
        ),
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handlePay() {
    if (!order || !window.Razorpay) {
      return;
    }
    try {
      await loadRazorpayScript();
    } catch {
      setError("Could not load the Razorpay checkout.");
      return;
    }
    if (!window.Razorpay || !order) {
      return;
    }
    const razorpay = new window.Razorpay({
      key: order.razorpay_key_id,
      amount: order.amount_paise,
      currency: order.currency,
      order_id: order.razorpay_order_id,
      prefill: {
        name: form.customer_name,
        email: form.customer_email,
        contact: form.customer_phone,
      },
      handler: async (details) => {
        try {
          await apiClient.post("/api/v1/order/verify", {
            razorpay_order_id: details.razorpay_order_id,
            razorpay_payment_id: details.razorpay_payment_id,
            razorpay_signature: details.razorpay_signature,
          });
          clearCartLines();
          if (getAccessToken()) {
            router.push(`/orders/${order.order_id}`);
            return;
          }
          setPaymentState("done");
        } catch {
          setPaymentState("failed");
        }
      },
      modal: {
        ondismiss: () => setPaymentState("idle"),
      },
    });
    razorpay.open();
  }

  return (
    <div className="mx-auto flex w-full max-w-6xl flex-1 flex-col gap-8 px-6 py-16">
      <div className="max-w-2xl space-y-2">
        <p className="text-xs font-semibold uppercase tracking-[0.3em] text-primary">
          Aura Royale
        </p>
        <h1 className="font-serif text-4xl font-semibold leading-tight text-foreground sm:text-5xl">
          Checkout
        </h1>
      </div>
      {order ? (
        <div className="grid gap-8 lg:grid-cols-[1fr_17rem] lg:items-start">
          <div className="space-y-6 rounded-2xl border border-border/70 bg-card p-8 shadow-sm">
            <h2 className="font-serif text-2xl font-semibold text-foreground">
              Order {order.order_id.slice(0, 8)}
            </h2>
            <p className="text-sm text-muted-foreground">
              Amount due: {formatPricePaise(order.amount_paise)}
            </p>
            {paymentState === "failed" ? (
              <p className="text-sm text-destructive">
                Payment verification failed. Please try again.
              </p>
            ) : null}
            {paymentState === "done" ? (
              <div className="space-y-4">
                <p className="text-sm text-foreground">
                  Payment successful. Your order is confirmed.
                </p>
                <Link
                  href="/"
                  className="inline-block text-sm font-medium text-primary underline-offset-4 hover:underline"
                >
                  Back to home
                </Link>
              </div>
            ) : (
              <Button
                type="button"
                className="h-12 px-6"
                onClick={handlePay}
              >
                Pay {formatPricePaise(order.amount_paise)}
              </Button>
            )}
          </div>
          <aside className="space-y-4 rounded-2xl border border-border/70 bg-card p-6 shadow-sm">
            <h2 className="font-serif text-2xl font-semibold text-foreground">
              Order summary
            </h2>
            <div className="space-y-2 text-sm">{orderedItems}</div>
            <div className="flex items-center justify-between border-t border-border/70 pt-4 text-base">
              <span className="font-medium text-foreground">Total</span>
              <span className="font-medium text-foreground">
                {formatPricePaise(totalPaise)}
              </span>
            </div>
            <p className="text-xs text-muted-foreground">
              Shipping is free on every order.
            </p>
          </aside>
        </div>
      ) : (
        <form
          className="grid gap-8 lg:grid-cols-[1fr_17rem] lg:items-start"
          onSubmit={handleSubmit}
        >
          <div className="space-y-6 rounded-2xl border border-border/70 bg-card p-8 shadow-sm">
            <h2 className="font-serif text-2xl font-semibold text-foreground">
              Shipping details
            </h2>
            <div className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="customer_name">Full name</Label>
                <Input
                  id="customer_name"
                  required
                  value={form.customer_name}
                  onChange={(event) =>
                    setFormEdits((current) => ({
                      ...current,
                      customer_name: event.target.value,
                    }))
                  }
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="customer_email">Email</Label>
                <Input
                  id="customer_email"
                  type="email"
                  required
                  value={form.customer_email}
                  onChange={(event) =>
                    setFormEdits((current) => ({
                      ...current,
                      customer_email: event.target.value,
                    }))
                  }
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="customer_phone">Phone</Label>
                <Input
                  id="customer_phone"
                  type="tel"
                  required
                  value={form.customer_phone}
                  onChange={(event) =>
                    setFormEdits((current) => ({
                      ...current,
                      customer_phone: event.target.value,
                    }))
                  }
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="shipping_address">Shipping address</Label>
                <Input
                  id="shipping_address"
                  required
                  value={form.shipping_address}
                  onChange={(event) =>
                    setFormEdits((current) => ({
                      ...current,
                      shipping_address: event.target.value,
                    }))
                  }
                />
              </div>
            </div>
            {error ? (
              <p className="text-sm text-destructive">{error}</p>
            ) : null}
            <Button type="submit" className="w-full" disabled={isSubmitting}>
              {isSubmitting ? "Creating order..." : "Create order"}
            </Button>
            <p className="text-center text-xs text-muted-foreground">
              You will complete payment with Razorpay after creating the order.
            </p>
          </div>
          <aside className="space-y-4 rounded-2xl border border-border/70 bg-card p-6 shadow-sm">
            <h2 className="font-serif text-2xl font-semibold text-foreground">
              Order summary
            </h2>
            <div className="space-y-2 text-sm">{orderedItems}</div>
            <div className="flex items-center justify-between border-t border-border/70 pt-4 text-base">
              <span className="font-medium text-foreground">Total</span>
              <span className="font-medium text-foreground">
                {formatPricePaise(totalPaise)}
              </span>
            </div>
            <p className="text-xs text-muted-foreground">
              Shipping is free on every order.
            </p>
          </aside>
        </form>
      )}
    </div>
  );
}
