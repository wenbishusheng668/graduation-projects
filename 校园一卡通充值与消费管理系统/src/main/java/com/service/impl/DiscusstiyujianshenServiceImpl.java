package com.service.impl;

import org.springframework.stereotype.Service;
import java.util.Map;
import java.util.List;

import com.baomidou.mybatisplus.mapper.Wrapper;
import com.baomidou.mybatisplus.mapper.EntityWrapper;
import com.baomidou.mybatisplus.plugins.Page;
import com.baomidou.mybatisplus.service.impl.ServiceImpl;
import com.utils.PageUtils;
import com.utils.Query;


import com.dao.DiscusstiyujianshenDao;
import com.entity.DiscusstiyujianshenEntity;
import com.service.DiscusstiyujianshenService;
import com.entity.vo.DiscusstiyujianshenVO;
import com.entity.view.DiscusstiyujianshenView;

@Service("discusstiyujianshenService")
public class DiscusstiyujianshenServiceImpl extends ServiceImpl<DiscusstiyujianshenDao, DiscusstiyujianshenEntity> implements DiscusstiyujianshenService {
	
	
    @Override
    public PageUtils queryPage(Map<String, Object> params) {
        Page<DiscusstiyujianshenEntity> page = this.selectPage(
                new Query<DiscusstiyujianshenEntity>(params).getPage(),
                new EntityWrapper<DiscusstiyujianshenEntity>()
        );
        return new PageUtils(page);
    }
    
    @Override
	public PageUtils queryPage(Map<String, Object> params, Wrapper<DiscusstiyujianshenEntity> wrapper) {
		  Page<DiscusstiyujianshenView> page =new Query<DiscusstiyujianshenView>(params).getPage();
	        page.setRecords(baseMapper.selectListView(page,wrapper));
	    	PageUtils pageUtil = new PageUtils(page);
	    	return pageUtil;
 	}

    
    @Override
	public List<DiscusstiyujianshenVO> selectListVO(Wrapper<DiscusstiyujianshenEntity> wrapper) {
 		return baseMapper.selectListVO(wrapper);
	}
	
	@Override
	public DiscusstiyujianshenVO selectVO(Wrapper<DiscusstiyujianshenEntity> wrapper) {
 		return baseMapper.selectVO(wrapper);
	}
	
	@Override
	public List<DiscusstiyujianshenView> selectListView(Wrapper<DiscusstiyujianshenEntity> wrapper) {
		return baseMapper.selectListView(wrapper);
	}

	@Override
	public DiscusstiyujianshenView selectView(Wrapper<DiscusstiyujianshenEntity> wrapper) {
		return baseMapper.selectView(wrapper);
	}


}
