"use client";

import { RotateCcw } from "lucide-react";
import { type FormEvent } from "react";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Checkbox } from "@/components/ui/checkbox";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  FRAGRANCE_FAMILY_FILTER_OPTIONS,
  GENDER_FILTER_OPTIONS,
  PRODUCT_SORT_OPTIONS,
  PRODUCT_TYPE_FILTER_OPTIONS,
  type FragranceFamilyFilter,
  type ProductGenderFilter,
  type ProductTypeFilter,
} from "@/features/catalog/lib/catalog-filters";
import type { ProductSort } from "@/features/catalog/types/catalog";

type CatalogFiltersProps = {
  search: string;
  typeFilter: ProductTypeFilter;
  familyFilter: FragranceFamilyFilter;
  genderFilter: ProductGenderFilter;
  minPrice: string;
  maxPrice: string;
  inStockOnly: boolean;
  sort: ProductSort;
  hasActiveFilters: boolean;
  onApplyTextFilters: (filters: {
    search: string;
    minPrice: string;
    maxPrice: string;
  }) => void;
  onTypeChange: (value: ProductTypeFilter) => void;
  onFamilyChange: (value: FragranceFamilyFilter) => void;
  onGenderChange: (value: ProductGenderFilter) => void;
  onInStockOnlyChange: (checked: boolean) => void;
  onSortChange: (value: ProductSort) => void;
  onReset: () => void;
};

type TextFiltersFormProps = {
  search: string;
  minPrice: string;
  maxPrice: string;
  onApplyTextFilters: CatalogFiltersProps["onApplyTextFilters"];
};

function TextFiltersForm({
  search,
  minPrice,
  maxPrice,
  onApplyTextFilters,
}: TextFiltersFormProps) {
  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);

    onApplyTextFilters({
      search: String(formData.get("search") ?? ""),
      minPrice: String(formData.get("minPrice") ?? ""),
      maxPrice: String(formData.get("maxPrice") ?? ""),
    });
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="space-y-2">
        <Label
          htmlFor="catalog-search"
          className="text-xs uppercase tracking-[0.16em] text-muted-foreground"
        >
          Search
        </Label>
        <Input
          id="catalog-search"
          name="search"
          type="search"
          defaultValue={search}
          placeholder="Name or notes"
        />
      </div>
      <div className="space-y-2">
        <p className="text-xs uppercase tracking-[0.16em] text-muted-foreground">
          Price range (₹)
        </p>
        <div className="grid grid-cols-2 gap-3">
          <div className="space-y-1.5">
            <Label htmlFor="catalog-min-price" className="text-xs font-normal">
              Min
            </Label>
            <Input
              id="catalog-min-price"
              name="minPrice"
              type="number"
              min={0}
              step={1}
              inputMode="numeric"
              defaultValue={minPrice}
              placeholder="199"
            />
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="catalog-max-price" className="text-xs font-normal">
              Max
            </Label>
            <Input
              id="catalog-max-price"
              name="maxPrice"
              type="number"
              min={0}
              step={1}
              inputMode="numeric"
              defaultValue={maxPrice}
              placeholder="499"
            />
          </div>
        </div>
      </div>
      <Button type="submit" className="w-full">
        Apply filters
      </Button>
    </form>
  );
}

export function CatalogFilters({
  search,
  typeFilter,
  familyFilter,
  genderFilter,
  minPrice,
  maxPrice,
  inStockOnly,
  sort,
  hasActiveFilters,
  onApplyTextFilters,
  onTypeChange,
  onFamilyChange,
  onGenderChange,
  onInStockOnlyChange,
  onSortChange,
  onReset,
}: CatalogFiltersProps) {
  return (
    <Card className="border border-border/70 shadow-sm lg:sticky lg:top-24">
      <CardHeader>
        <div className="flex items-start justify-between gap-4">
          <div className="space-y-1">
            <CardTitle>Filters</CardTitle>
            <CardDescription>Find your signature scent.</CardDescription>
          </div>
          <Button
            type="button"
            variant="ghost"
            size="sm"
            onClick={onReset}
            disabled={!hasActiveFilters}
          >
            <RotateCcw />
            Reset
          </Button>
        </div>
      </CardHeader>
      <CardContent className="space-y-5">
        <TextFiltersForm
          key={`${search}|${minPrice}|${maxPrice}`}
          search={search}
          minPrice={minPrice}
          maxPrice={maxPrice}
          onApplyTextFilters={onApplyTextFilters}
        />

        <div className="h-px bg-border" />

        <div className="space-y-4">
          <div className="space-y-2">
            <Label
              htmlFor="catalog-type"
              className="text-xs uppercase tracking-[0.16em] text-muted-foreground"
            >
              Product type
            </Label>
            <Select
              value={typeFilter}
              onValueChange={(value) => onTypeChange(value as ProductTypeFilter)}
            >
              <SelectTrigger id="catalog-type" className="w-full">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {PRODUCT_TYPE_FILTER_OPTIONS.map((option) => (
                  <SelectItem key={option.value} value={option.value}>
                    {option.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          <div className="space-y-2">
            <Label
              htmlFor="catalog-family"
              className="text-xs uppercase tracking-[0.16em] text-muted-foreground"
            >
              Fragrance family
            </Label>
            <Select
              value={familyFilter}
              onValueChange={(value) =>
                onFamilyChange(value as FragranceFamilyFilter)
              }
            >
              <SelectTrigger id="catalog-family" className="w-full">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {FRAGRANCE_FAMILY_FILTER_OPTIONS.map((option) => (
                  <SelectItem key={option.value} value={option.value}>
                    {option.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          <div className="space-y-2">
            <Label
              htmlFor="catalog-gender"
              className="text-xs uppercase tracking-[0.16em] text-muted-foreground"
            >
              Gender
            </Label>
            <Select
              value={genderFilter}
              onValueChange={(value) =>
                onGenderChange(value as ProductGenderFilter)
              }
            >
              <SelectTrigger id="catalog-gender" className="w-full">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {GENDER_FILTER_OPTIONS.map((option) => (
                  <SelectItem key={option.value} value={option.value}>
                    {option.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          <div className="flex items-center gap-2 pt-1">
            <Checkbox
              id="catalog-in-stock"
              checked={inStockOnly}
              onCheckedChange={(checked) => onInStockOnlyChange(checked === true)}
            />
            <Label htmlFor="catalog-in-stock" className="font-normal">
              In stock only
            </Label>
          </div>

          <div className="space-y-2">
            <Label
              htmlFor="catalog-sort"
              className="text-xs uppercase tracking-[0.16em] text-muted-foreground"
            >
              Sort by
            </Label>
            <Select
              value={sort}
              onValueChange={(value) => onSortChange(value as ProductSort)}
            >
              <SelectTrigger id="catalog-sort" className="w-full">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {PRODUCT_SORT_OPTIONS.map((option) => (
                  <SelectItem key={option.value} value={option.value}>
                    {option.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
