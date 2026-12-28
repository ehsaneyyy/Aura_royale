import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import axios from "axios";

import type { User } from "@/features/auth/types/user";
import { useMounted } from "@/hooks/use-mounted";
import { apiClient } from "@/lib/api/client";
import {
  getAccessToken,
  removeAccessToken,
  saveAccessToken,
} from "@/lib/auth/token-storage";

const AUTH_ME_QUERY_KEY = ["auth", "me"] as const;

type AccessTokenResponse = {
  access_token: string;
  token_type: string;
};

async function fetchCurrentUser(): Promise<User | null> {
  if (!getAccessToken()) {
    return null;
  }

  try {
    const response = await apiClient.get<User>("/api/v1/auth/me");
    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error) && error.response?.status === 401) {
      removeAccessToken();
      return null;
    }
    throw error;
  }
}

export function useCurrentUser() {
  const mounted = useMounted();
  const query = useQuery({
    queryKey: AUTH_ME_QUERY_KEY,
    queryFn: fetchCurrentUser,
    retry: false,
  });

  return {
    ...query,
    data: mounted ? query.data : undefined,
    isPending: !mounted || query.isPending,
  };
}

type LoginPayload = {
  email: string;
  password: string;
};

export function useLogin() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (payload: LoginPayload) => {
      const response = await apiClient.post<AccessTokenResponse>(
        "/api/v1/auth/login",
        payload,
      );
      saveAccessToken(response.data.access_token);
      const user = await fetchCurrentUser();
      queryClient.setQueryData(AUTH_ME_QUERY_KEY, user);
      queryClient.removeQueries({ queryKey: ["orders"] });
      queryClient.removeQueries({ queryKey: ["order"] });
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
      const registration = await apiClient.post<User>(
        "/api/v1/auth/register",
        payload,
      );
      const loginResponse = await apiClient.post<AccessTokenResponse>(
        "/api/v1/auth/login",
        {
          email: payload.email,
          password: payload.password,
        },
      );
      saveAccessToken(loginResponse.data.access_token);
      const currentUser = await fetchCurrentUser();
      const resolvedUser = currentUser ?? registration.data;
      queryClient.setQueryData(AUTH_ME_QUERY_KEY, resolvedUser);
      queryClient.removeQueries({ queryKey: ["orders"] });
      queryClient.removeQueries({ queryKey: ["order"] });
      return resolvedUser;
    },
  });
}

export function useLogout() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async () => {
      removeAccessToken();
      queryClient.setQueryData(AUTH_ME_QUERY_KEY, null);
      queryClient.removeQueries({ queryKey: ["orders"] });
      queryClient.removeQueries({ queryKey: ["order"] });
    },
  });
}
