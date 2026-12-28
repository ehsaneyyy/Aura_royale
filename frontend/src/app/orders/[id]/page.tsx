import type { Metadata } from "next";

import { OrderDetail } from "@/features/auth/components/order-detail";

type OrderDetailPageProps = {
  params: Promise<{ id: string }>;
};

export const metadata: Metadata = {
  title: "Order Detail | Aura Royale",
};

export default async function OrderDetailPage({ params }: OrderDetailPageProps) {
  const { id } = await params;

  return <OrderDetail orderId={id} />;
}
