"""Link management and matching API endpoints"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.services.link_matcher import LinkMatcherService

router = APIRouter(prefix="/api/v1/links", tags=["Link Management"])


@router.post("/match/{link_id}/post/{post_id}")
async def match_link_to_post(
    link_id: int,
    post_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Manually match a link to an Instagram post
    
    Use this when automatic matching doesn't work or needs correction.
    """
    service = LinkMatcherService(db)
    success, message = await service.manually_match_link_to_post(link_id, post_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    return {"success": True, "message": message}


@router.delete("/match/{link_id}")
async def unmatch_link(
    link_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Remove link-to-post association
    
    Unlinks a link from its associated post.
    """
    service = LinkMatcherService(db)
    success, message = await service.unmatch_link_from_post(link_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    return {"success": True, "message": message}


@router.post("/auto-match/{user_id}")
async def auto_match_links(
    user_id: str,
    time_window_hours: int = Query(24, ge=1, le=168, description="Time window for matching (1-168 hours)"),
    db: AsyncSession = Depends(get_db)
):
    """
    Automatically match all unmatched links to posts
    
    Uses timestamp matching: links created around the same time as post publication.
    
    **Matching logic:**
    - Finds posts published within +/- time_window_hours of link creation
    - Picks the closest match
    
    **Returns:** Number of links successfully matched
    """
    service = LinkMatcherService(db)
    matched_count, total_unmatched = await service.auto_match_all_unmatched_links(
        user_id, time_window_hours
    )
    
    return {
        "success": True,
        "matched": matched_count,
        "total_unmatched": total_unmatched,
        "message": f"Matched {matched_count} of {total_unmatched} links"
    }


@router.get("/unmatched/{user_id}")
async def get_unmatched_links(
    user_id: str,
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all unmatched links for a user
    
    Returns links that haven't been associated with any Instagram post yet.
    """
    service = LinkMatcherService(db)
    links = await service.get_unmatched_links(user_id, limit)
    
    return {
        "links": [
            {
                "link_id": link.id,
                "short_code": link.short_code,
                "merge_url": link.merge_url,
                "amazon_asin": link.amazon_asin,
                "product_title": link.product_title,
                "created_at": link.created_at
            }
            for link in links
        ],
        "total": len(links)
    }


@router.get("/suggestions/{link_id}")
async def get_post_suggestions(
    link_id: int,
    limit: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db)
):
    """
    Get suggested posts for a link
    
    Returns a list of posts that might be good matches for this link,
    along with the reason for the suggestion.
    
    **Helpful for manual matching!**
    """
    service = LinkMatcherService(db)
    suggestions = await service.get_post_suggestions_for_link(link_id, limit)
    
    return {
        "suggestions": [
            {
                "post_id": post.id,
                "instagram_post_id": post.instagram_post_id,
                "post_type": post.post_type.value,
                "post_url": post.post_url,
                "published_at": post.published_at,
                "caption": post.caption[:100] + "..." if post.caption and len(post.caption) > 100 else post.caption,
                "reason": reason
            }
            for post, reason in suggestions
        ],
        "total": len(suggestions)
    }

