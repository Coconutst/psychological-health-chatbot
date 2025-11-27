"""心理咨询API端点 - 基于LangChain Tools架构"""

import logging
from typing import Any, Optional
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.configs.database import get_db
from app.services.chat_flow_service import ChatFlowService
from app.api.endpoints.auth import get_current_user_optional, get_current_user
from app.models.user import User

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建API路由器
router = APIRouter()

# 请求模型
class ChatRequest(BaseModel):
    """聊天请求模型"""
    message: str = Field(..., description="用户消息")  
    conversation_id: Optional[str] = Field(None, description="会话ID")
    model: str = Field("deepseek-chat", description="模型名称")
    stream: bool = Field(True, description="是否流式响应")

class SystemStatusResponse(BaseModel):
    """系统状态响应模型"""
    tools_active: bool = Field(True, description="LangChain Tools状态")
    controller_active: bool = Field(True, description="心理咨询控制器状态")
    database_active: bool = Field(True, description="数据库状态")
    vector_store_active: bool = Field(True, description="向量存储状态")
    system_status: str = Field("healthy", description="系统状态")

class AnalysisResponse(BaseModel):
    """消息分析响应模型"""
    intent: str = Field(..., description="意图识别")
    confidence: float = Field(..., description="置信度")
    explanation: str = Field(..., description="分析说明")
    crisis_level: str = Field(..., description="危机等级")
    crisis_confidence: float = Field(..., description="危机检测置信度")
    crisis_explanation: str = Field(..., description="危机分析说明")
    requires_intervention: bool = Field(..., description="是否需要干预")
    timestamp: str = Field(..., description="时间戳")

@router.post("/chat")
async def psychological_chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: Optional[Any] = Depends(get_current_user_optional)
):
    """心理咨询聊天接口 - 基于LangChain Tools，支持流式和非流式响应"""
    
    logger.info(f"[API] 收到聊天请求: {request.message[:50]}...")
    logger.info(f"[API] 请求参数 - model: {request.model}, stream: {request.stream}")
    
    # 生成会话ID
    user_id = getattr(current_user, 'user_id', 'anonymous')
    conversation_id = request.conversation_id or f"user_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    try:
        if not request.stream:
            return await ChatFlowService.process_non_stream_chat(
                message=request.message,
                conversation_id=conversation_id,
                user=current_user,
                db=db,
                model=request.model
            )

        return StreamingResponse(
            ChatFlowService.process_stream_chat(
                message=request.message,
                conversation_id=conversation_id,
                user=current_user,
                db=db
            ),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Conversation-ID": conversation_id
            }
        )

    except Exception as e:
        logger.error(f"[API] 聊天请求处理异常: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"处理请求失败: {str(e)}"
        )

@router.get("/status", response_model=SystemStatusResponse)
async def get_system_status():
    """获取系统状态"""
    try:
        # 这里可以添加实际的健康检查逻辑
        # 例如检查LangChain Tools是否正常工作
        
        return SystemStatusResponse(
            tools_active=True,
            controller_active=True,
            database_active=True,
            vector_store_active=True,
            system_status="healthy"
        )
        
    except Exception as e:
        return SystemStatusResponse(
            tools_active=False,
            controller_active=False,
            database_active=False,
            vector_store_active=False,
            system_status=f"error: {str(e)}"
        )

@router.post("/analyze")
async def analyze_message(
    request: ChatRequest,
    current_user: User = Depends(get_current_user)
):
    """分析消息（仅分析，不生成回复）"""
    try:
        # 临时返回模拟数据，实际应集成到 ChatFlowService 中
        # 如果需要保留此端点，建议将分析逻辑也移至 ChatFlowService
        
        route_result = {
            "intent": "general_consultation",
            "confidence": 0.8,
            "explanation": "用户寻求一般心理咨询"
        }
        
        crisis_assessment = {
            "risk_level": "low",
            "confidence": 0.9,
            "explanation": "未检测到明显风险"
        }
        
        return {
            "intent": route_result["intent"],
            "confidence": route_result["confidence"],
            "explanation": route_result["explanation"],
            "crisis_level": crisis_assessment["risk_level"],
            "crisis_confidence": crisis_assessment["confidence"],
            "crisis_explanation": crisis_assessment["explanation"],
            "requires_intervention": crisis_assessment["risk_level"] in ["high", "medium"],
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"消息分析失败: {str(e)}"
        )

@router.get("/agents/info")
async def get_agents_info():
    """获取LangChain Tools信息（保持向后兼容的路径）"""
    return {
        "tools": [
            {
                "name": "Intent Analysis Tool",
                "description": "分析用户输入意图并确定处理策略",
                "capabilities": ["意图识别", "置信度评估", "路由决策"]
            },
            {
                "name": "Safety Check Tool",
                "description": "识别自伤、自杀等高风险内容，调用安全流程",
                "capabilities": ["危机检测", "风险评估", "安全干预"]
            },
            {
                "name": "Document Retrieval Tool",
                "description": "负责向ChromaDB执行向量检索与关键词检索",
                "capabilities": ["向量检索", "关键词检索", "RRF融合"]
            },
            {
                "name": "Document Reranking Tool",
                "description": "对检索结果进行Cross-Encoder精排",
                "capabilities": ["文档重排序", "相关性评分", "结果优化"]
            },
            {
                "name": "Answer Generation Tool",
                "description": "基于检索结果和用户情绪生成最终回复",
                "capabilities": ["情绪分析", "回复生成", "情绪支持"]
            }
        ],
        "workflow": {
            "description": "用户输入 → 意图分析 → 安全检测 → 文档检索 → 文档重排序 → 答案生成",
            "features": ["LangChain Tools架构", "安全检测", "知识检索", "情绪支持", "个性化回复"]
        }
    }
