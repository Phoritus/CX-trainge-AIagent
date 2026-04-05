export type Category = 'support' | 'sales' | 'finance' | 'unknown'
export type Urgency = 'low' | 'medium' | 'high' | 'critical'
export type Sentiment = 'positive' | 'neutral' | 'negative'

export interface IntegrationResult {
  system: 'zendesk' | 'salesforce' | 'omise' | 'none'
  reference_id: string
  url: string | null
  note: string
  payload: Record<string, unknown>
}

export interface TriageResponse {
  trace_id: string
  category: Category
  urgency: Urgency
  sentiment: Sentiment
  summary: string
  integration: IntegrationResult
  route: string[]
  model_name: string
  estimated_input_tokens: number
  estimated_output_tokens: number
  estimated_cost_usd: number
}
