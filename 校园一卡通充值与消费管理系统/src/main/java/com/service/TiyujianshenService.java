package com.service;

import com.baomidou.mybatisplus.mapper.Wrapper;
import com.baomidou.mybatisplus.service.IService;
import com.utils.PageUtils;
import com.entity.TiyujianshenEntity;
import java.util.List;
import java.util.Map;
import com.entity.vo.TiyujianshenVO;
import org.apache.ibatis.annotations.Param;
import com.entity.view.TiyujianshenView;


/**
 * 体育健身
 *
 * 
 * @email 
 * @date 2025-04-14 15:56:53
 */
public interface TiyujianshenService extends IService<TiyujianshenEntity> {

    PageUtils queryPage(Map<String, Object> params);
    
   	List<TiyujianshenVO> selectListVO(Wrapper<TiyujianshenEntity> wrapper);
   	
   	TiyujianshenVO selectVO(@Param("ew") Wrapper<TiyujianshenEntity> wrapper);
   	
   	List<TiyujianshenView> selectListView(Wrapper<TiyujianshenEntity> wrapper);
   	
   	TiyujianshenView selectView(@Param("ew") Wrapper<TiyujianshenEntity> wrapper);
   	
   	PageUtils queryPage(Map<String, Object> params,Wrapper<TiyujianshenEntity> wrapper);

   	

}

