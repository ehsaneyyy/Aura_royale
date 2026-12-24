import {
  FRAGRANCE_FAMILY_LABELS,
  GENDER_LABELS,
  PRODUCT_SORT_LABELS,
  PRODUCT_TYPE_PLURAL_LABELS,
} from "@/features/catalog/lib/catalog-format";
import type {
  FragranceFamily,
  ProductGender,
  ProductSort,
  ProductType,
} from "@/features/catalog/types/catalog";

export const CATALOG_PAGE_SIZE = 6;

export type ProductTypeFilter = ProductType | "all";
export type FragranceFamilyFilter = FragranceFamily | "all";
export type ProductGenderFilter = ProductGender | "all";

export const PRODUCT_TYPE_FILTER_OPTIONS: {
  value: ProductTypeFilter;
  label: string;
}[] = [
  { value: "all", label: "All products" },
  { value: "car-perfume", label: PRODUCT_TYPE_PLURAL_LABELS["car-perfume"] },
  { value: "attar-oil", label: PRODUCT_TYPE_PLURAL_LABELS["attar-oil"] },
  { value: "body-spray", label: PRODUCT_TYPE_PLURAL_LABELS["body-spray"] },
];

export const FRAGRANCE_FAMILY_FILTER_OPTIONS: {
  value: FragranceFamilyFilter;
  label: string;
}[] = [
  { value: "all", label: "All families" },
  { value: "woody", label: FRAGRANCE_FAMILY_LABELS.woody },
  { value: "amber", label: FRAGRANCE_FAMILY_LABELS.amber },
  { value: "citrus", label: FRAGRANCE_FAMILY_LABELS.citrus },
  { value: "aquatic", label: FRAGRANCE_FAMILY_LABELS.aquatic },
  { value: "floral", label: FRAGRANCE_FAMILY_LABELS.floral },
  { value: "musk", label: FRAGRANCE_FAMILY_LABELS.musk },
];

export const GENDER_FILTER_OPTIONS: {
  value: ProductGenderFilter;
  label: string;
}[] = [
  { value: "all", label: "All genders" },
  { value: "men", label: GENDER_LABELS.men },
  { value: "women", label: GENDER_LABELS.women },
  { value: "unisex", label: GENDER_LABELS.unisex },
];

export const PRODUCT_SORT_OPTIONS: { value: ProductSort; label: string }[] = [
  { value: "newest", label: PRODUCT_SORT_LABELS.newest },
  { value: "price_asc", label: PRODUCT_SORT_LABELS.price_asc },
  { value: "price_desc", label: PRODUCT_SORT_LABELS.price_desc },
  { value: "name_asc", label: PRODUCT_SORT_LABELS.name_asc },
];

export function parseProductTypeFilter(value: string | null): ProductType | undefined {
  if (value === "car-perfume" || value === "attar-oil" || value === "body-spray") {
    return value;
  }

  return undefined;
}

export function parseFragranceFamilyFilter(
  value: string | null,
): FragranceFamily | undefined {
  if (
    value === "woody" ||
    value === "amber" ||
    value === "citrus" ||
    value === "aquatic" ||
    value === "floral" ||
    value === "musk"
  ) {
    return value;
  }

  return undefined;
}

export function parseProductGenderFilter(
  value: string | null,
): ProductGender | undefined {
  if (value === "men" || value === "women" || value === "unisex") {
    return value;
  }

  return undefined;
}

export function parseProductSort(value: string | null): ProductSort {
  if (
    value === "newest" ||
    value === "price_asc" ||
    value === "price_desc" ||
    value === "name_asc"
  ) {
    return value;
  }

  return "newest";
}

export function parsePositiveInteger(value: string | null): number | undefined {
  if (!value) {
    return undefined;
  }

  const parsedValue = Number(value);

  if (!Number.isInteger(parsedValue) || parsedValue < 0) {
    return undefined;
  }

  return parsedValue;
}

export function parseRupeesToPaise(value: string | null): number | undefined {
  const rupees = parsePositiveInteger(value);

  if (rupees === undefined) {
    return undefined;
  }

  return rupees * 100;
}
