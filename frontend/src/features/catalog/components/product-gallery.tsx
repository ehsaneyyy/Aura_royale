"use client";

import Image from "next/image";
import { useState } from "react";

import type { ProductImage } from "@/features/catalog/types/catalog";
import { cn } from "@/lib/utils";

type ProductGalleryProps = {
  images: ProductImage[];
  productName: string;
};

export function ProductGallery({ images, productName }: ProductGalleryProps) {
  const sortedImages = [...images].sort((a, b) => a.position - b.position);
  const [selectedImageUrl, setSelectedImageUrl] = useState<string | null>(
    sortedImages[0]?.url ?? null,
  );
  const selectedImage =
    sortedImages.find((image) => image.url === selectedImageUrl) ??
    sortedImages[0];

  if (!selectedImage) {
    return (
      <div className="flex aspect-[4/5] w-full items-center justify-center rounded-xl border border-border/70 bg-muted text-sm text-muted-foreground">
        No image available
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="relative aspect-[4/5] w-full overflow-hidden rounded-xl border border-border/70 bg-muted shadow-sm">
        <Image
          src={selectedImage.url}
          alt={selectedImage.alt_text || productName}
          fill
          unoptimized
          priority
          sizes="(min-width: 1024px) 520px, 100vw"
          className="object-cover"
        />
      </div>
      {sortedImages.length > 1 ? (
        <div className="flex flex-wrap gap-3">
          {sortedImages.map((image) => (
            <button
              key={image.url}
              type="button"
              onClick={() => setSelectedImageUrl(image.url)}
              aria-label={`View ${image.alt_text || productName}`}
              aria-pressed={selectedImage.url === image.url}
              className={cn(
                "relative aspect-[4/5] w-20 overflow-hidden rounded-lg border bg-muted outline-none transition-all focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2",
                selectedImage.url === image.url
                  ? "border-primary ring-2 ring-primary/30"
                  : "border-border/70 opacity-75 hover:opacity-100",
              )}
            >
              <Image
                src={image.url}
                alt=""
                fill
                unoptimized
                sizes="80px"
                className="object-cover"
              />
            </button>
          ))}
        </div>
      ) : null}
    </div>
  );
}
