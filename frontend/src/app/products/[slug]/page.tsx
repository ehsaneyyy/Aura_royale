import type { Metadata } from "next";
import { Suspense } from "react";

import {
  ProductDetailSkeleton,
  ProductDetailView,
} from "@/features/catalog/components/product-detail-view";

type ProductDetailPageProps = {
  params: Promise<{ slug: string }>;
};

export const metadata: Metadata = {
  title: "Fragrance Details | Aura Royale",
  description:
    "Explore fragrance notes, available sizes, and pricing from Aura Royale.",
};

async function ProductDetailContent({ params }: ProductDetailPageProps) {
  const { slug } = await params;

  return <ProductDetailView key={slug} slug={slug} />;
}

export default function ProductDetailPage({ params }: ProductDetailPageProps) {
  return (
    <main className="mx-auto w-full max-w-6xl flex-1 px-6 py-10">
      <Suspense fallback={<ProductDetailSkeleton />}>
        <ProductDetailContent params={params} />
      </Suspense>
    </main>
  );
}
