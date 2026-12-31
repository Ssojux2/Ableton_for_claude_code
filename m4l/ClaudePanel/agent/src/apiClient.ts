import type { AnthropicLike, RequestOptions, RequestParams, StreamLike } from "./agent";

export const NO_KEY = "API 키가 없습니다. 채팅 창의 API 키 버튼에서 키를 넣으세요.";

/**
 * The Agent takes one client for its whole life. This one swaps the real client underneath, so a new
 * key keeps the conversation. A stream that has already started goes on with the old key.
 */
export class SwappableClient implements AnthropicLike {
  #key: string | null = null;
  #client: AnthropicLike | null = null;
  readonly #make: (apiKey: string) => AnthropicLike;

  constructor(make: (apiKey: string) => AnthropicLike) {
    this.#make = make;
  }

  setKey(apiKey: string | null): void {
    if (apiKey === this.#key) return;
    this.#client = apiKey ? this.#make(apiKey) : null;
    this.#key = apiKey;
  }

  readonly messages = {
    stream: (params: RequestParams, options: RequestOptions): StreamLike => {
      if (!this.#client) throw new Error(NO_KEY);
      return this.#client.messages.stream(params, options);
    },
  };
}
