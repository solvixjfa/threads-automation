import { serve } from "https://deno.land/std@0.168.0/http/server.ts";
import { createClient } from "npm:@supabase/supabase-js@2";

serve(async (req) => {
  const appBaseUrl = Deno.env.get("APP_BASE_URL") || "https://app.ixiera.online";
  let redirectPath = "/settings/integrations";

  try {
    const url = new URL(req.url);
    const code = url.searchParams.get("code");
    const state = url.searchParams.get("state");
    const errorReason = url.searchParams.get("error_reason") || url.searchParams.get("error");

    if (errorReason) {
      return Response.redirect(`${appBaseUrl}${redirectPath}?ig_error=${encodeURIComponent(errorReason)}`, 302);
    }
    if (!code || !state) {
      return Response.redirect(`${appBaseUrl}${redirectPath}?ig_error=Missing_code_or_state`, 302);
    }

    const supabaseUrl = Deno.env.get("SUPABASE_URL")!;
    const serviceRoleKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
    const supabase = createClient(supabaseUrl, serviceRoleKey);

    // 1. Verifikasi State
    const { data: stateData, error: stateError } = await supabase
      .schema("threads")
      .from("oauth_states")
      .select("user_id, redirect_after, expires_at")
      .eq("state", state)
      .eq("platform", "instagram")
      .eq("used", false)
      .single();

    if (stateError || !stateData) {
      return Response.redirect(`${appBaseUrl}${redirectPath}?ig_error=Invalid_or_expired_state`, 302);
    }

    if (stateData.expires_at && new Date(stateData.expires_at).getTime() < Date.now()) {
      return Response.redirect(`${appBaseUrl}${redirectPath}?ig_error=Invalid_or_expired_state`, 302);
    }

    if (stateData.redirect_after) {
      redirectPath = stateData.redirect_after;
    }

    await supabase.schema("threads").from("oauth_states").update({ used: true }).eq("state", state);

    // 2. Tukar Code dengan Short-Lived Instagram User Token
    const igAppId = Deno.env.get("INSTAGRAM_APP_ID") || Deno.env.get("META_APP_ID")!;
    const igAppSecret = Deno.env.get("INSTAGRAM_APP_SECRET") || Deno.env.get("META_APP_SECRET")!;
    const redirectUri = Deno.env.get("INSTAGRAM_REDIRECT_URI")!;

    const shortRes = await fetch("https://api.instagram.com/oauth/access_token", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({
        client_id: igAppId,
        client_secret: igAppSecret,
        grant_type: "authorization_code",
        redirect_uri: redirectUri,
        code,
      }),
    });
    const shortData = await shortRes.json();
    if (shortData.error_message || shortData.error) {
      throw new Error(shortData.error_message || shortData.error?.message || JSON.stringify(shortData));
    }

    const shortToken = shortData.access_token;

    // 3. Tukar Short-Lived Token menjadi Long-Lived Token (60 hari)
    const longRes = await fetch(
      `https://graph.instagram.com/access_token?grant_type=ig_exchange_token&client_secret=${encodeURIComponent(igAppSecret)}&access_token=${encodeURIComponent(shortToken)}`
    );
    const longData = await longRes.json();
    if (longData.error) {
      throw new Error(longData.error.message || JSON.stringify(longData.error));
    }

    const longToken = longData.access_token;
    const expiresAt = new Date(Date.now() + (longData.expires_in || 5184000) * 1000).toISOString();

    // 4. Ambil Profil Instagram Business/Creator
    const meRes = await fetch(
      `https://graph.instagram.com/v22.0/me?fields=user_id,username,name,account_type,profile_picture_url&access_token=${encodeURIComponent(longToken)}`
    );
    const meData = await meRes.json();
    if (meData.error) {
      throw new Error(meData.error.message || JSON.stringify(meData.error));
    }

    const igUserId = String(meData.user_id || meData.id);
    const username = meData.username || igUserId;

    // 5. Cek kepemilikan akun IG
    const { data: existingAcc } = await supabase
      .schema("threads")
      .from("social_accounts")
      .select("id, user_id")
      .eq("platform", "instagram")
      .eq("platform_user_id", igUserId)
      .maybeSingle();

    if (existingAcc && existingAcc.user_id !== stateData.user_id) {
      return Response.redirect(
        `${appBaseUrl}${redirectPath}?ig_error=${encodeURIComponent("Akun Instagram ini sudah terhubung ke akun Ixiera lain.")}`,
        302
      );
    }

    const payload = {
      user_id: stateData.user_id,
      platform: "instagram",
      platform_user_id: igUserId,
      username,
      display_name: meData.name || username,
      profile_picture_url: meData.profile_picture_url || null,
      connection_status: "connected",
      access_token: longToken,
      token_expires_at: expiresAt,
      scopes: [
        "instagram_business_basic",
        "instagram_business_content_publish",
        "instagram_business_manage_comments",
        "instagram_business_manage_messages",
        "instagram_business_manage_insights",
      ],
      metadata: {
        account_type: meData.account_type || "BUSINESS",
      },
      kill_switch: false,
      last_error: null,
      connected_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };

    if (existingAcc) {
      const { error: updErr } = await supabase
        .schema("threads")
        .from("social_accounts")
        .update(payload)
        .eq("id", existingAcc.id);
      if (updErr) throw new Error("DB Update Error: " + updErr.message);
    } else {
      const { error: insErr } = await supabase
        .schema("threads")
        .from("social_accounts")
        .insert(payload);
      if (insErr) throw new Error("DB Insert Error: " + insErr.message);
    }

    return Response.redirect(
      `${appBaseUrl}${redirectPath}?ig_connected=true&ig_username=${encodeURIComponent(username)}`,
      302
    );
  } catch (err: any) {
    console.error("Instagram Callback Error:", err);
    return Response.redirect(
      `${appBaseUrl}${redirectPath}?ig_error=${encodeURIComponent(err.message)}`,
      302
    );
  }
});
