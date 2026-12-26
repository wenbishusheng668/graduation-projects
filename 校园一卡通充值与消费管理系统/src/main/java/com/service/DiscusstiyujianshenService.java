package com.service;

import com.baomidou.mybatisplus.mapper.Wrapper;
import com.baomidou.mybatisplus.service.IService;
import com.utils.PageUtils;
import com.entity.DiscusstiyujianshenEntity;
import java.util.List;
import java.util.Map;
import com.entity.vo.DiscusstiyujianshenVO;
import org.apache.ibatis.annotations.Param;
import com.entity.view.DiscusstiyujianshenView;


/**
 * 体育健身评论表
 *
 * 
 * @email 
 * @date 2025-04-14 15:56:54
 */
public interface DiscusstiyujianshenService extends IService<DiscusstiyujianshenEntity> {

    PageUtils queryPage(Map<String, Object> params);
    
   	List<DiscusstiyujianshenVO> selectListVO(Wrapper<DiscusstiyujianshenEntity> wrapper);
   	
   	DiscusstiyujianshenVO selectVO(@Param("ew") Wrapper<DiscusstiyujianshenEntity> wrapper);
   	
   	List<DiscusstiyujianshenView> selectListView(Wrapper<DiscusstiyujianshenEntity> wrapper);
   	
   	DiscusstiyujianshenView selectView(@Param("ew") Wrapper<DiscusstiyujianshenEntity> wrapper);
   	
   	PageUtils queryPage(Map<String, Object> params,Wrapper<DiscusstiyujianshenEntity> wrapper);

   	

}

