// ====================================
// Tennis Rules Admin ETL - Edge Function
// ====================================
// 데이터 관리 (삭제 및 업로드 상태 확인)

import { serve } from "https://deno.land/std@0.224.0/http/server.ts";
import { createClient } from "https://esm.sh/@supabase/supabase-js@2.43.4";

const corsHeaders = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS, GET",
};

serve(async (req) => {
  if (req.method === "OPTIONS") {
    return new Response(null, { headers: corsHeaders });
  }

  try {
    const supabaseUrl = Deno.env.get("SUPABASE_URL");
    // 새 비밀 키(sb_secret_)를 먼저 쓰고, 없으면 예전 키를 쓴다
    const supabaseServiceKey = JSON.parse(Deno.env.get("SUPABASE_SECRET_KEYS") ?? "{}").default ?? Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");

    if (!supabaseUrl || !supabaseServiceKey) {
      console.error("Missing environment variables: SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY");
      throw new Error("Server configuration error: Missing environment variables.");
    }

    // AUTH CHECK
    // 요청 본문의 adminKey가 ADMIN_PASSWORD 시크릿 또는 Service Role Key와 일치해야 합니다.
    // 설정되지 않은(빈) 시크릿은 비교 대상에서 제외하여 인증 우회를 막습니다.
    // Better practice: User Auth (Supabase Auth) -> Check if user is admin.
    const adminPassword = Deno.env.get("ADMIN_PASSWORD");
    const reqJson = await req.json();
    const { action, fileName, adminKey } = reqJson; // Expect adminKey in body

    const validKeys = [supabaseServiceKey, adminPassword].filter(Boolean);
    if (typeof adminKey !== "string" || !adminKey || !validKeys.includes(adminKey)) {
      console.error("[tennis-etl] Unauthorized access attempt.");
      return new Response(JSON.stringify({ error: "Unauthorized" }), {
        status: 401,
        headers: { ...corsHeaders, "Content-Type": "application/json" }
      });
    }

    const supabaseClient = createClient(supabaseUrl, supabaseServiceKey);
    console.log(`[tennis-etl] Received action: ${action}, fileName: ${fileName}`);

    if (action === "list_sources") {
      const { data, error } = await supabaseClient
        .from('tennis_rules')
        .select('source_file');

      if (error) {
        console.error("[tennis-etl] Database error:", error);
        throw error;
      }

      const sources = [...new Set(data.map((item: any) => item.source_file))];
      console.log(`[tennis-etl] Found ${sources.length} unique sources.`);

      return new Response(JSON.stringify({ sources }), {
        headers: { ...corsHeaders, "Content-Type": "application/json" }
      });
    }

    if (action === "delete_source") {
      if (!fileName) throw new Error("fileName is required for deletion");

      console.log(`[tennis-etl] Deleting source: ${fileName}`);
      const { data, error, count } = await supabaseClient
        .from('tennis_rules')
        .delete({ count: 'exact' })
        .eq('source_file', fileName);

      if (error) {
        console.error("[tennis-etl] Delete error:", error);
        throw error;
      }

      console.log(`[tennis-etl] Deleted rows count: ${count}`);
      return new Response(JSON.stringify({ message: `Successfully deleted ${fileName}` }), {
        headers: { ...corsHeaders, "Content-Type": "application/json" }
      });
    }

    return new Response(JSON.stringify({ error: "Invalid action" }), {
      status: 400,
      headers: { ...corsHeaders, "Content-Type": "application/json" }
    });

  } catch (error) {
    console.error("[tennis-etl] Unhandled error:", (error as any).message);
    return new Response(JSON.stringify({ error: (error as any).message }), {
      status: 500,
      headers: { ...corsHeaders, "Content-Type": "application/json" }
    });
  }
});
