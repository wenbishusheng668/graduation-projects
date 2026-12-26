package com.dao;

import com.entity.TiyujianshenEntity;
import com.baomidou.mybatisplus.mapper.BaseMapper;
import java.util.List;
import java.util.Map;
import com.baomidou.mybatisplus.mapper.Wrapper;
import com.baomidou.mybatisplus.plugins.pagination.Pagination;

import org.apache.ibatis.annotations.Param;
import com.entity.vo.TiyujianshenVO;
import com.entity.view.TiyujianshenView;


/**
 * 体育健身
 * 
 * 
 * @email 
 * @date 2025-04-14 15:56:53
 */
public interface TiyujianshenDao extends BaseMapper<TiyujianshenEntity> {
	
	List<TiyujianshenVO> selectListVO(@Param("ew") Wrapper<TiyujianshenEntity> wrapper);
	
	TiyujianshenVO selectVO(@Param("ew") Wrapper<TiyujianshenEntity> wrapper);
	
	List<TiyujianshenView> selectListView(@Param("ew") Wrapper<TiyujianshenEntity> wrapper);

	List<TiyujianshenView> selectListView(Pagination page,@Param("ew") Wrapper<TiyujianshenEntity> wrapper);

	
	TiyujianshenView selectView(@Param("ew") Wrapper<TiyujianshenEntity> wrapper);
	

}
