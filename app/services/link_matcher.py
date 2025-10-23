"""Service for matching Merge links to Instagram posts"""

import logging
from typing import List, Optional, Tuple
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_

from app.models.merge_link import MergeLink
from app.models.instagram_post import InstagramPost

logger = logging.getLogger(__name__)


class LinkMatcherService:
    """
    Service for matching affiliate links to Instagram posts
    
    Strategies:
    1. Timestamp matching - match based on when link was created vs post published
    2. Manual matching - user manually assigns links to posts
    3. Caption matching - find links mentioned in post captions
    """
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def match_link_to_post_by_timestamp(
        self,
        link_id: int,
        time_window_hours: int = 24
    ) -> Optional[InstagramPost]:
        """
        Match a link to a post based on creation timestamps
        
        Logic: Find posts published within +/- time_window_hours of link creation
        
        Args:
            link_id: Link to match
            time_window_hours: Time window for matching (default 24 hours)
            
        Returns:
            Matched post or None
        """
        try:
            # Get link
            link_result = await self.db.execute(
                select(MergeLink).where(MergeLink.id == link_id)
            )
            link = link_result.scalars().first()
            
            if not link or link.instagram_post_id:
                # Link doesn't exist or already matched
                return None
            
            # Find posts published around the time link was created
            time_window = timedelta(hours=time_window_hours)
            time_from = link.created_at - time_window
            time_to = link.created_at + time_window
            
            posts_result = await self.db.execute(
                select(InstagramPost)
                .where(
                    and_(
                        InstagramPost.user_id == link.user_id,
                        InstagramPost.published_at >= time_from,
                        InstagramPost.published_at <= time_to
                    )
                )
                .order_by(InstagramPost.published_at.desc())
            )
            posts = posts_result.scalars().all()
            
            if not posts:
                logger.info(f"No posts found in time window for link {link_id}")
                return None
            
            # If multiple posts, pick the closest one
            closest_post = min(posts, key=lambda p: abs((p.published_at - link.created_at).total_seconds()))
            
            logger.info(f"Matched link {link_id} to post {closest_post.id} by timestamp")
            return closest_post
            
        except Exception as e:
            logger.error(f"Error matching link by timestamp: {e}")
            return None
    
    async def match_link_to_post_by_asin(
        self,
        link_id: int
    ) -> List[InstagramPost]:
        """
        Find posts that might mention the same product (ASIN)
        
        This can help identify which posts promoted the same product
        
        Args:
            link_id: Link to match
            
        Returns:
            List of potentially matching posts
        """
        try:
            # Get link
            link_result = await self.db.execute(
                select(MergeLink).where(MergeLink.id == link_id)
            )
            link = link_result.scalars().first()
            
            if not link or not link.amazon_asin:
                return []
            
            # Find other links with same ASIN
            other_links_result = await self.db.execute(
                select(MergeLink)
                .where(
                    and_(
                        MergeLink.user_id == link.user_id,
                        MergeLink.amazon_asin == link.amazon_asin,
                        MergeLink.instagram_post_id.isnot(None)
                    )
                )
            )
            other_links = other_links_result.scalars().all()
            
            # Get posts from those links
            post_ids = [l.instagram_post_id for l in other_links if l.instagram_post_id]
            
            if not post_ids:
                return []
            
            posts_result = await self.db.execute(
                select(InstagramPost).where(InstagramPost.id.in_(post_ids))
            )
            return posts_result.scalars().all()
            
        except Exception as e:
            logger.error(f"Error matching by ASIN: {e}")
            return []
    
    async def manually_match_link_to_post(
        self,
        link_id: int,
        post_id: int
    ) -> Tuple[bool, str]:
        """
        Manually assign a link to a post
        
        Args:
            link_id: Link ID
            post_id: Post ID
            
        Returns:
            Tuple of (success, message)
        """
        try:
            # Get link
            link_result = await self.db.execute(
                select(MergeLink).where(MergeLink.id == link_id)
            )
            link = link_result.scalars().first()
            
            if not link:
                return False, "Link not found"
            
            # Get post
            post_result = await self.db.execute(
                select(InstagramPost).where(InstagramPost.id == post_id)
            )
            post = post_result.scalars().first()
            
            if not post:
                return False, "Post not found"
            
            # Verify same user
            if link.user_id != post.user_id:
                return False, "Link and post belong to different users"
            
            # Assign
            link.instagram_post_id = post_id
            await self.db.commit()
            
            logger.info(f"Manually matched link {link_id} to post {post_id}")
            return True, "Link matched to post successfully"
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error in manual matching: {e}")
            return False, f"Error: {str(e)}"
    
    async def unmatch_link_from_post(self, link_id: int) -> Tuple[bool, str]:
        """
        Remove link-to-post association
        
        Args:
            link_id: Link ID
            
        Returns:
            Tuple of (success, message)
        """
        try:
            link_result = await self.db.execute(
                select(MergeLink).where(MergeLink.id == link_id)
            )
            link = link_result.scalars().first()
            
            if not link:
                return False, "Link not found"
            
            link.instagram_post_id = None
            await self.db.commit()
            
            logger.info(f"Unmatched link {link_id} from post")
            return True, "Link unmatched successfully"
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error unmatching link: {e}")
            return False, f"Error: {str(e)}"
    
    async def auto_match_all_unmatched_links(
        self,
        user_id: str,
        time_window_hours: int = 24
    ) -> Tuple[int, int]:
        """
        Automatically match all unmatched links for a user
        
        Args:
            user_id: User identifier
            time_window_hours: Time window for timestamp matching
            
        Returns:
            Tuple of (matched_count, total_unmatched)
        """
        try:
            # Get all unmatched links
            links_result = await self.db.execute(
                select(MergeLink).where(
                    and_(
                        MergeLink.user_id == user_id,
                        MergeLink.instagram_post_id.is_(None)
                    )
                )
            )
            unmatched_links = links_result.scalars().all()
            
            matched_count = 0
            
            for link in unmatched_links:
                post = await self.match_link_to_post_by_timestamp(
                    link.id, time_window_hours
                )
                
                if post:
                    link.instagram_post_id = post.id
                    matched_count += 1
            
            await self.db.commit()
            
            logger.info(f"Auto-matched {matched_count} of {len(unmatched_links)} links for user {user_id}")
            return matched_count, len(unmatched_links)
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error in auto-matching: {e}")
            return 0, 0
    
    async def get_unmatched_links(
        self,
        user_id: str,
        limit: int = 100
    ) -> List[MergeLink]:
        """
        Get all unmatched links for a user
        
        Args:
            user_id: User identifier
            limit: Maximum number of results
            
        Returns:
            List of unmatched links
        """
        result = await self.db.execute(
            select(MergeLink)
            .where(
                and_(
                    MergeLink.user_id == user_id,
                    MergeLink.instagram_post_id.is_(None)
                )
            )
            .order_by(MergeLink.created_at.desc())
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_post_suggestions_for_link(
        self,
        link_id: int,
        limit: int = 5
    ) -> List[Tuple[InstagramPost, str]]:
        """
        Get suggested posts for a link with reason for suggestion
        
        Args:
            link_id: Link ID
            limit: Maximum number of suggestions
            
        Returns:
            List of (post, reason) tuples
        """
        suggestions = []
        
        try:
            # Get link
            link_result = await self.db.execute(
                select(MergeLink).where(MergeLink.id == link_id)
            )
            link = link_result.scalars().first()
            
            if not link:
                return []
            
            # Strategy 1: Timestamp matching
            time_match = await self.match_link_to_post_by_timestamp(link_id, time_window_hours=48)
            if time_match:
                time_diff = abs((time_match.published_at - link.created_at).total_seconds() / 3600)
                reason = f"Published {time_diff:.1f} hours after link creation"
                suggestions.append((time_match, reason))
            
            # Strategy 2: Same ASIN matches
            if link.amazon_asin:
                asin_matches = await self.match_link_to_post_by_asin(link_id)
                for post in asin_matches[:3]:
                    if post.id != (time_match.id if time_match else None):
                        reason = f"Previously promoted same product (ASIN: {link.amazon_asin})"
                        suggestions.append((post, reason))
            
            # Limit results
            return suggestions[:limit]
            
        except Exception as e:
            logger.error(f"Error getting post suggestions: {e}")
            return []

