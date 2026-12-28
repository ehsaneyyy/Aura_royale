import type { Metadata } from "next";
import { Suspense } from "react";

import {
  ProductDetailSkeleton,
  ProductDetailView,
} from "@/features/catalog/components/product-detail-view";
import { siteName, siteUrl } from "@/lib/site";

type ProductDetailPageProps = {
  params: Promise<{ slug: string }>;
};

type MetadataProduct = {
  name: string;
  description: string;
  images?: { url: string; alt_text?: string }[];
};

const fallbackTitle = "Fragrance Details";
const fallbackDescription =
  "Explore fragrance notes, available sizes, and pricing from Aura Royale.";

function getApiBaseUrl() {
  return (
    process.env.NEXT_PUBLIC_API_URL?.replace(/\/+$/, "") ??
    "http://localhost:8000"
  );
}

async function fetchProductForMetadata(
  slug: string,
): Promise<MetadataProduct | null> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 3500);

  try {
    const response = await fetch(
      `${getApiBaseUrl()}/api/v1/product/${encodeURIComponent(slug)}`,
      {
        next: { revalidate: 3600 },
        signal: controller.signal,
      },
    );
    if (!response.ok) {
      return null;
    }
    return (await response.json()) as MetadataProduct;
  } catch {
    return null;
  } finally {
    clearTimeout(timeout);
  }
}

function truncateDescription(description: string): string {
  const normalized = description.replace(/\s+/g, " ").trim();
  if (normalized.length <= 160) {
    return normalized;
  }
  return `${normalized.slice(0, 157).trimEnd()}...`;
}

export async function generateMetadata({
  params,
}: ProductDetailPageProps): Promise<Metadata> {
  const { slug } = await params;
  const canonical = `/products/${slug}`;
  const product = await fetchProductForMetadata(slug);

  if (!product) {
    return {
      title: fallbackTitle,
      description: fallbackDescription,
      alternates: { canonical },
    };
  }

  const title = product.name;
  const description = truncateDescription(product.description);
  const image = product.images?.[0]?.url ?? `/images/products/${slug}.jpg`;
  const imageAlt = product.images?.[0]?.alt_text ?? product.name;

  return {
    title,
    description,
    alternates: { canonical },
    openGraph: {
      type: "website",
      locale: "en_IN",
      url: `${siteUrl}${canonical}`,
      siteName,
      title: `${title} | ${siteName}`,
      description,
      images: [{ url: image, alt: imageAlt }],
    },
    twitter: {
      card: "summary_large_image",
      title: `${title} | ${siteName}`,
      description,
      images: [image],
    },
  };
}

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
