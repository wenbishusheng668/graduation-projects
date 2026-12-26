package com.dao;

import com.entity.DiscusstiyujianshenEntity;
import com.baomidou.mybatisplus.mapper.BaseMapper;
import java.util.List;
import java.util.Map;
import com.baomidou.mybatisplus.mapper.Wrapper;
import com.baomidou.mybatisplus.plugins.pagination.Pagination;

import org.apache.ibatis.annotations.Param;
import com.entity.vo.DiscusstiyujianshenVO;
import com.entity.view.DiscusstiyujianshenView;


/**
 * 体育健身评论表
 * 
 * 
 * @email 
 * @date 2025-04-14 15:56:54
 */
public interface DiscusstiyujianshenDao extends BaseMapper<DiscusstiyujianshenEntity> {
	
	List<DiscusstiyujianshenVO> selectListVO(@Param("ew") Wrapper<DiscusstiyujianshenEntity> wrapper);
	
	DiscusstiyujianshenVO selectVO(@Param("ew") Wrapper<DiscusstiyujianshenEntity> wrapper);
	
	List<DiscusstiyujianshenView> selectListView(@Param("ew") Wrapper<DiscusstiyujianshenEntity> wrapper);

	List<DiscusstiyujianshenView> selectListView(Pagination page,@Param("ew") Wrapper<DiscusstiyujianshenEntity> wrapper);

	
	DiscusstiyujianshenView selectView(@Param("ew") Wrapper<DiscusstiyujianshenEntity> wrapper);
	

}
