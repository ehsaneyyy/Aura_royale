import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import type { User } from "@/features/auth/types/user";
import { apiClient } from "@/lib/api/client";
import {
  removeAccessToken,
  saveAccessToken,
} from "@/lib/auth/token-storage";

export function useCurrentUser() {
  return useQuery({
    queryKey: ["auth", "me"],
    queryFn: async () => {
      const response = await apiClient.get<User>("/api/v1/auth/me");
      return response.data;
    },
    retry: false,
  });
}

type LoginPayload = {
  email: string;
  password: string;
};

export function useLogin() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (payload: LoginPayload) => {
      const response = await apiClient.post<{
        access_token: string;
        token_type: string;
      }>("/api/v1/auth/login", payload);
      saveAccessToken(response.data.access_token);
      await queryClient.invalidateQueries({ queryKey: ["auth", "me"] });
      return response.data;
    },
  });
}

type RegisterPayload = {
  email: string;
  password: string;
  full_name: string;
};

export function useRegister() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (payload: RegisterPayload) => {
      const response = await apiClient.post<User>(
        "/api/v1/auth/register",
        payload,
      );
      return response.data;
    },
  });
}

export function useLogout() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async () => {
      removeAccessToken();
      await queryClient.invalidateQueries({ queryKey: ["auth", "me"] });
    },
  });
}
