import axios from "axios";

export function isNotFoundError(error: unknown): boolean {
  return axios.isAxiosError(error) && error.response?.status === 404;
}

export function getApiErrorMessage(
  error: unknown,
  fallbackMessage = "Something went wrong. Please try again.",
): string {
  if (axios.isAxiosError(error)) {
    if (!error.response) {
      return "Could not reach the server. Make sure the backend is running and try again.";
    }

    const responseData = error.response.data as { detail?: unknown } | undefined;

    if (typeof responseData?.detail === "string" && responseData.detail.trim()) {
      return responseData.detail;
    }
  }

  return fallbackMessage;
}
