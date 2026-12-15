import { serve } from "https://deno.land/std@0.168.0/http/server.ts";
import { createClient } from "npm:@supabase/supabase-js@2";

const corsHeaders = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
};

const IG_GRAPH_BASE = "https://graph.instagram.com/v22.0";

async function waitForIgContainer(containerId: string, accessToken: string, maxAttempts = 12): Promise<void> {
  for (let i = 0; i < maxAttempts; i++) {
    const res = await fetch(
      `${IG_GRAPH_BASE}/${containerId}?fields=status_code,status&access_token=${encodeURIComponent(accessToken)}`
    );
    const data = await res.json();
    const statusCode = data?.status_code;
    if (statusCode === "FINISHED" || statusCode === "PUBLISHED") return;
    if (statusCode === "ERROR" || statusCode === "EXPIRED") {
      throw new Error(`Instagram media container failed (${statusCode}): ${data?.status || JSON.stringify(data)}`);
    }
    await new Promise((r) => setTimeout(r, 1500));
  }
}

async function publishToInstagram(
  igUserId: string,
  accessToken: string,
  post: any
): Promise<{ mediaId: string; permalink: string | null }> {
  const mediaItems: Array<{ url: string; type?: string }> = Array.isArray(post.media_items)
    ? post.media_items.filter((m: any) => m && typeof m.url === "string" && m.url.trim().length > 0)
    : [];

  if (mediaItems.length === 0) {
    throw new Error("Instagram memerlukan minimal 1 media (gambar atau video) untuk dipublikasikan.");
  }

  const caption = (post.caption || "").trim();
  const isCarousel = post.post_type === "carousel" || mediaItems.length > 1;
  const isReel = !isCarousel && (post.post_type === "reel" || (mediaItems[0]?.type || "").toUpperCase() === "VIDEO");

  let topContainerId = "";

  if (isCarousel) {
    // Instagram Carousel mendukung 2 hingga 10 slide
    const items = mediaItems.slice(0, 10);
    const childIds: string[] = [];

    for (const item of items) {
      const isVideoItem = (item.type || "").toUpperCase() === "VIDEO" || /\.(mp4|mov|webm)(\?|$)/i.test(item.url);
      const childParams: Record<string, string> = {
        is_carousel_item: "true",
        access_token: accessToken,
      };
      if (isVideoItem) {
        childParams.media_type = "VIDEO";
        childParams.video_url = item.url;
      } else {
        childParams.image_url = item.url;
      }

      const childRes = await fetch(`${IG_GRAPH_BASE}/${igUserId}/media`, {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: new URLSearchParams(childParams),
      });
      const childData = await childRes.json();
      if (childData.error || !childData.id) {
        throw new Error(childData.error?.message || `Gagal membuat slide carousel IG: ${JSON.stringify(childData)}`);
      }
      await waitForIgContainer(childData.id, accessToken, isVideoItem ? 15 : 6);
      childIds.push(childData.id);
    }

    const parentParams: Record<string, string> = {
      media_type: "CAROUSEL",
      children: childIds.join(","),
      access_token: accessToken,
    };
    if (caption) parentParams.caption = caption;

    const parentRes = await fetch(`${IG_GRAPH_BASE}/${igUserId}/media`, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams(parentParams),
    });
    const parentData = await parentRes.json();
    if (parentData.error || !parentData.id) {
      throw new Error(parentData.error?.message || `Gagal membuat parent carousel IG: ${JSON.stringify(parentData)}`);
    }
    topContainerId = parentData.id;
    await waitForIgContainer(topContainerId, accessToken, 8);
  } else if (isReel) {
    const reelParams: Record<string, string> = {
      media_type: "REELS",
      video_url: mediaItems[0].url,
      share_to_feed: "true",
      access_token: accessToken,
    };
    if (caption) reelParams.caption = caption;

    const reelRes = await fetch(`${IG_GRAPH_BASE}/${igUserId}/media`, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams(reelParams),
    });
    const reelData = await reelRes.json();
    if (reelData.error || !reelData.id) {
      throw new Error(reelData.error?.message || `Gagal membuat container Reels IG: ${JSON.stringify(reelData)}`);
    }
    topContainerId = reelData.id;
    await waitForIgContainer(topContainerId, accessToken, 18);
  } else {
    // Single Image fallback
    const imgParams: Record<string, string> = {
      image_url: mediaItems[0].url,
      access_token: accessToken,
    };
    if (caption) imgParams.caption = caption;

    const imgRes = await fetch(`${IG_GRAPH_BASE}/${igUserId}/media`, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams(imgParams),
    });
    const imgData = await imgRes.json();
    if (imgData.error || !imgData.id) {
      throw new Error(imgData.error?.message || `Gagal membuat container gambar IG: ${JSON.stringify(imgData)}`);
    }
    topContainerId = imgData.id;
    await waitForIgContainer(topContainerId, accessToken, 6);
  }

  // Publish container
  const pubRes = await fetch(`${IG_GRAPH_BASE}/${igUserId}/media_publish`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      creation_id: topContainerId,
      access_token: accessToken,
    }),
  });
  const pubData = await pubRes.json();
  if (pubData.error || !pubData.id) {
    throw new Error(pubData.error?.message || `Gagal publish media IG: ${JSON.stringify(pubData)}`);
  }

  let permalink: string | null = null;
  try {
    const infoRes = await fetch(
      `${IG_GRAPH_BASE}/${pubData.id}?fields=permalink&access_token=${encodeURIComponent(accessToken)}`
    );
    const infoData = await infoRes.json();
    if (infoData?.permalink) permalink = infoData.permalink;
  } catch {
    // non-blocking
  }

  return { mediaId: pubData.id, permalink };
}

serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: corsHeaders });

  try {
    const supabaseUrl = Deno.env.get("SUPABASE_URL")!;
    const serviceRoleKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
    const supabase = createClient(supabaseUrl, serviceRoleKey);
    const now = new Date().toISOString();

    // =========================================================================
    // 1. PIPELINE THREADS (100% STABIL - TIDAK DIUBAH)
    // =========================================================================
    const { data: duePosts, error: fetchErr } = await supabase
      .schema("threads").from("scheduled_posts").select("*, threads_accounts(*)")
      .eq("status", "scheduled").lte("scheduled_for", now).order("sequence_number", { ascending: true }).limit(10);

    if (fetchErr) throw fetchErr;
    const results: any[] = [];

    for (const post of duePosts || []) {
      const account = post.threads_accounts;
      if (!account || account.kill_switch || account.connection_status === "suspended") continue;

      const accessToken = account.settings?.access_token || "";
      const userId = account.threads_user_id;

      if (!accessToken || !userId) {
        await supabase.schema("threads").from("scheduled_posts").update({ last_error: "Missing access token or threads_user_id" }).eq("id", post.id);
        results.push({ platform: "threads", post_id: post.id, status: "error", error: "Missing token" });
        continue;
      }

      let replyToMediaId: string | null = null;
      if (post.parent_id) {
        const { data: parentPost } = await supabase.schema("threads").from("scheduled_posts").select("status, published_media_id").eq("id", post.parent_id).single();
        if (!parentPost || parentPost.status !== "published" || !parentPost.published_media_id) continue;
        replyToMediaId = parentPost.published_media_id;
      }

      await supabase.schema("threads").from("scheduled_posts").update({ status: "publishing", attempts: (post.attempts || 0) + 1 }).eq("id", post.id);

      try {
        let creationId = post.creation_id;
        if (!creationId) {
          const bodyParams: Record<string, string> = {
            media_type: post.media?.url ? (post.media.type || "IMAGE") : "TEXT",
            text: post.text || "",
            access_token: accessToken,
          };
          if (post.media?.url) {
            bodyParams.image_url = post.media.url;
          }
          if (post.media?.location_id) bodyParams.location_id = String(post.media.location_id);
          if (replyToMediaId) bodyParams.reply_to_id = replyToMediaId;
          if (post.share_to_instagram) bodyParams.crossreshare_to_ig = "true";

          const createRes = await fetch(`https://graph.threads.net/v1.0/${userId}/threads`, {
            method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: new URLSearchParams(bodyParams),
          });
          const createData = await createRes.json();
          if (createData.error) throw new Error(createData.error.message || JSON.stringify(createData.error));
          creationId = createData.id;
          await supabase.schema("threads").from("scheduled_posts").update({ creation_id: creationId }).eq("id", post.id);
        }

        const pubRes = await fetch(`https://graph.threads.net/v1.0/${userId}/threads_publish`, {
          method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" },
          body: new URLSearchParams({ creation_id: creationId, access_token: accessToken }),
        });
        const pubData = await pubRes.json();
        if (pubData.error) throw new Error(pubData.error.message || JSON.stringify(pubData.error));

        await supabase.schema("threads").from("scheduled_posts").update({
          status: "published", published_media_id: pubData.id, last_error: null,
        }).eq("id", post.id);

        await supabase.schema("threads").from("posts").upsert({
          account_id: account.id,
          threads_media_id: pubData.id,
          posted_at: new Date().toISOString(),
        }, { onConflict: "threads_media_id" });

        if (replyToMediaId) await new Promise((r) => setTimeout(r, 2500));
        results.push({ platform: "threads", post_id: post.id, status: "published", media_id: pubData.id });
      } catch (err: any) {
        const isFailedPermanently = (post.attempts || 1) >= 5;
        await supabase.schema("threads").from("scheduled_posts").update({
          status: isFailedPermanently ? "failed" : "scheduled", last_error: err.message,
        }).eq("id", post.id);
        results.push({ platform: "threads", post_id: post.id, status: "error", error: err.message });
      }
    }

    // =========================================================================
    // 2. MULTI-PLATFORM PIPELINE: INSTAGRAM (CAROUSEL, REELS, SINGLE IMAGE)
    // =========================================================================
    const { data: dueSocialPosts } = await supabase
      .schema("threads")
      .from("social_scheduled_posts")
      .select("*, social_accounts(*)")
      .eq("platform", "instagram")
      .eq("status", "pending")
      .lte("scheduled_for", now)
      .order("scheduled_for", { ascending: true })
      .limit(10);

    for (const sPost of dueSocialPosts || []) {
      const sAccount = sPost.social_accounts;
      if (!sAccount || sAccount.kill_switch || sAccount.connection_status === "suspended") continue;

      const accessToken = sAccount.access_token || sAccount.metadata?.access_token || "";
      const igUserId = sAccount.platform_user_id;

      if (!accessToken || !igUserId) {
        await supabase
          .schema("threads")
          .from("social_scheduled_posts")
          .update({ status: "failed", error_message: "Missing Instagram access_token or platform_user_id" })
          .eq("id", sPost.id);
        results.push({ platform: "instagram", post_id: sPost.id, status: "error", error: "Missing IG credentials" });
        continue;
      }

      const nextAttempt = (sPost.retry_count || 0) + 1;
      await supabase
        .schema("threads")
        .from("social_scheduled_posts")
        .update({ status: "processing", retry_count: nextAttempt })
        .eq("id", sPost.id);

      try {
        const { mediaId, permalink } = await publishToInstagram(igUserId, accessToken, sPost);

        await supabase
          .schema("threads")
          .from("social_scheduled_posts")
          .update({
            status: "published",
            published_at: new Date().toISOString(),
            platform_post_id: mediaId,
            platform_permalink: permalink,
            error_message: null,
            updated_at: new Date().toISOString(),
          })
          .eq("id", sPost.id);

        results.push({ platform: "instagram", post_id: sPost.id, status: "published",
            published_at: new Date().toISOString(), media_id: mediaId, permalink });
      } catch (err: any) {
        const isFailedPermanently = nextAttempt >= 5;
        await supabase
          .schema("threads")
          .from("social_scheduled_posts")
          .update({
            status: isFailedPermanently ? "failed" : "pending",
            error_message: err.message,
            updated_at: new Date().toISOString(),
          })
          .eq("id", sPost.id);
        results.push({ platform: "instagram", post_id: sPost.id, status: "error", error: err.message });
      }
    }

    return new Response(JSON.stringify({ success: true, processed: results }), {
      headers: { ...corsHeaders, "Content-Type": "application/json" },
    });
  } catch (err: any) {
    return new Response(JSON.stringify({ error: err.message }), {
      status: 500,
      headers: { ...corsHeaders, "Content-Type": "application/json" },
    });
  }
});
