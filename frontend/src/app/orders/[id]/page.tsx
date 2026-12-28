import type { Metadata } from "next";
import { Suspense } from "react";

import { OrderDetail } from "@/features/auth/components/order-detail";

type OrderDetailPageProps = {
  params: Promise<{ id: string }>;
};

export const metadata: Metadata = {
  title: "Order Detail",
  robots: { index: false, follow: false },
};

async function OrderDetailContent({ params }: OrderDetailPageProps) {
  const { id } = await params;

  return <OrderDetail orderId={id} />;
}

export default function OrderDetailPage({ params }: OrderDetailPageProps) {
  return (
    <Suspense
      fallback={
        <main className="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-8 px-6 py-16">
          <p className="text-sm text-muted-foreground">Loading order...</p>
        </main>
      }
    >
      <OrderDetailContent params={params} />
    </Suspense>
  );
}
